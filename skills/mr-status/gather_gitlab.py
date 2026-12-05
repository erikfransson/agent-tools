#!/usr/bin/env python3
"""Print the facts behind the status of every open merge request of the GitLab project of the current directory.

Usage: python3 gather_gitlab.py
Needs an authenticated `glab`. Prints one JSON document on stdout.
"""
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

EXCERPT = 700


def api(path):
    out = subprocess.run(['glab', 'api', '--paginate', path], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f'glab api {path} failed: {out.stderr.strip()}')
    # --paginate concatenates the JSON arrays of the pages
    text = out.stdout.strip().replace('][', ',')
    return json.loads(text) if text else []


def excerpt(body, full=False):
    body = ' '.join(body.split())
    return body if full or len(body) <= EXCERPT else body[:EXCERPT] + ' ...'


def gather(project, mr):
    iid = mr['iid']
    base = f'projects/{project}/merge_requests/{iid}'
    detail = api(base)
    approvals = api(f'{base}/approvals')
    commits = api(f'{base}/commits?per_page=100')
    discussions = api(f'{base}/discussions?per_page=100')
    pipeline = detail.get('head_pipeline') or {}
    failed_jobs = []
    if pipeline.get('status') == 'failed':
        jobs = api(f'projects/{project}/pipelines/{pipeline["id"]}/jobs?scope[]=failed&per_page=100')
        failed_jobs = sorted({j['name'] for j in jobs})
    threads = []
    for d in discussions:
        notes = [n for n in d['notes'] if not n.get('system')]
        if not notes:
            continue
        resolvable = [n for n in notes if n.get('resolvable')]
        threads.append({
            'resolved': bool(resolvable) and all(n.get('resolved') for n in resolvable),
            'resolvable': bool(resolvable),
            'inline': notes[0].get('position') is not None,
            'n_notes': len(notes),
            'first_author': notes[0]['author']['username'],
            'first_time': notes[0]['created_at'][:16],
            # a reviewer's opening note holds the findings and the verdict, so it stays whole
            'first_text': excerpt(notes[0]['body'], full=notes[0]['author']['id'] != mr['author']['id']),
            'last_author': notes[-1]['author']['username'],
            'last_time': notes[-1]['created_at'][:16],
            'last_text': excerpt(notes[-1]['body']) if len(notes) > 1 else None,
        })
    return {
        'iid': iid,
        'title': mr['title'],
        'author': mr['author']['username'],
        'source_branch': mr['source_branch'],
        'target_branch': mr['target_branch'],
        'draft': mr.get('draft'),
        'created': mr['created_at'][:16],
        'updated': mr['updated_at'][:16],
        'merge_status': detail.get('detailed_merge_status'),
        'has_conflicts': detail.get('has_conflicts'),
        'pipeline': pipeline.get('status'),
        'failed_jobs': failed_jobs,
        'assignees': [a['username'] for a in mr.get('assignees', [])],
        'requested_reviewers': [r['username'] for r in mr.get('reviewers', [])],
        'approved_by': [a['user']['username'] for a in approvals.get('approved_by', [])],
        'upvotes': mr.get('upvotes'),
        'commits': sorted((c['created_at'][:16], c['title']) for c in commits)[-10:],
        'threads': threads,
    }


# read the project from the remote, since older glab has no `repo view -F json`
remote = subprocess.run(['git', 'remote', 'get-url', 'origin'], capture_output=True, text=True)
if remote.returncode != 0:
    sys.exit(f'git remote get-url origin failed: {remote.stderr.strip()}')
match = re.search(r'gitlab\.com[:/](.+?)(?:\.git)?/?$', remote.stdout.strip())
if not match:
    sys.exit(f'origin is not a gitlab.com remote: {remote.stdout.strip()}')
project = match.group(1).replace('/', '%2F')
me = api('user')['username']
open_mrs = api(f'projects/{project}/merge_requests?state=opened&per_page=100')
with ThreadPoolExecutor(8) as pool:
    mrs = list(pool.map(lambda mr: gather(project, mr), open_mrs))
sources = {mr['source_branch']: mr['iid'] for mr in mrs}
for mr in mrs:
    mr['stacked_on'] = sources.get(mr['target_branch'])
json.dump({'me': me, 'project': project.replace('%2F', '/'), 'merge_requests': mrs}, sys.stdout, indent=1)
print()
