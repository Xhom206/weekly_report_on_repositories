import requests
import datetime
import os

token = os.environ.get('GITHUB_TOKEN')
headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

repos = requests.get("https://api.github.com/user/repos", headers=headers).json()
print(repos)
now = datetime.datetime.now(datetime.timezone.utc)
week_ago = now - datetime.timedelta(days=7)
fourteen_days_ago = now - datetime.timedelta(days=14)

print("--- ОТЧЕТ ПО РЕПОЗИТОРИЯМ ---")

for repo in repos:
    name = repo["name"]
    print(f"\nРепозиторий: {name}")
    
    commits_url = f"https://api.github.com/repos/{repo['full_name']}/commits"
    commits = requests.get(commits_url, headers=headers).json()
    
    if commits and isinstance(commits, list):
        last_commit_date = datetime.datetime.strptime(commits[0]["commit"]["author"]["date"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        if last_commit_date < week_ago:
            print(f"  🔴 КРАСНЫЙ ФЛАГ: Нет коммитов с {last_commit_date.strftime('%Y-%m-%d')}")
        else:
            print(f"  🟢 Активность есть (последний коммит: {last_commit_date.strftime('%Y-%m-%d')})")
    else:
         print("  ⚠️ Нет коммитов или ошибка доступа")

    prs_url = f"https://api.github.com/repos/{repo['full_name']}/pulls"
    prs = requests.get(prs_url, headers=headers).json()
    
    if isinstance(prs, list):
        for pr in prs:
            created_at = datetime.datetime.strptime(pr["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            if created_at < fourteen_days_ago:
                print(f"  🔴 КРАСНЫЙ ФЛАГ: PR '{pr['title']}' висит с {created_at.strftime('%Y-%m-%d')}")
