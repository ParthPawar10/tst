#!/usr/bin/env python3
import re

# Read the file
with open('d:\\Datcol\\datcol-platform\\backend\\app\\api\\admin.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the pattern
pattern = r'    if "admin" not in current_user\.role:\s+raise HTTPException\(\s+status_code=status\.HTTP_403_FORBIDDEN,\s+detail="Admin access required"\s+\)'
replacement = '    check_admin_role(current_user)'

new_content = re.sub(pattern, replacement, content, flags=re.MULTILINE | re.DOTALL)

# Write the file back
with open('d:\\Datcol\\datcol-platform\\backend\\app\\api\\admin.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Replaced admin role checks")
