import re 
with open('cafe_api/settings.py', 'r', encoding='utf-8') as f: 
    content = f.read() 
content = re.sub(r"'rest_framework_simplejwt',\s*", '', content) 
with open('cafe_api/settings.py', 'w', encoding='utf-8') as f: 
    f.write(content) 
print('? simplejwt удален из INSTALLED_APPS') 
