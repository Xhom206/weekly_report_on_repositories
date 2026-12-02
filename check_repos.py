import requests
import datetime
import os

token = os.environ.get('GITHUB_TOKEN')
if not token: raise ValueError("❌ Ошибка: Переменная окружения GITHUB_TOKEN не найдена!")
headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
repos = requests.get("https://api.github.com/user/repos", headers=headers, params={"visibility": "all", "affiliation": "owner,collaborator,organization_member"}).json()

now = datetime.datetime.now(datetime.timezone.utc); print(f"🕐 Время проверки: {now.strftime('%Y-%m-%d %H:%M')}")
week_ago = now - datetime.timedelta(days=7)
fourteen_days_ago = now - datetime.timedelta(days=14)

print(f"\n📊 --- ОТЧЕТ ПО РЕПОЗИТОРИЯМ ({len(repos)} репозиториев) ---")

for repo in repos:
    name = repo["name"]; full_name = repo["full_name"]
    print(f"\n 📁 Репозиторий: {name} ({repo['private'] and '🔒 приватный' or '🌐 публичный'})")
    
    commits_url = f"https://api.github.com/repos/{full_name}/commits"
    commits = requests.get(commits_url, headers=headers, params={"per_page": 1}).json()
    
    if commits and isinstance(commits, list):
        last_commit_date = datetime.datetime.strptime(commits[0]["commit"]["author"]["date"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        if last_commit_date < week_ago:
            print(f"   🔴 КРАСНЫЙ ФЛАГ: Нет коммитов с {last_commit_date.strftime('%Y-%m-%d')}")
        else:
            print(f"  🟢 Активность есть (последний коммит: {last_commit_date.strftime('%Y-%m-%d')})")
    else:
         print("  ⚠️ Нет коммитов или ошибка доступа")

    prs_url = f"https://api.github.com/repos/{full_name}/pulls"
    prs = requests.get(prs_url, headers=headers).json()
    
    if isinstance(prs, list):
        for pr in prs:
            created_at = datetime.datetime.strptime(pr["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            if created_at < fourteen_days_ago:
                print(f"  🔴 КРАСНЫЙ ФЛАГ: PR '{pr['title']}' висит с {created_at.strftime('%Y-%m-%d')}")
