with open("main.py", "r", encoding="utf-8") as file:
    content = file.read()

clean_content = content.replace("\u00A0", " ")

with open("main.py", "w", encoding="utf-8") as file:
    file.write(clean_content)

print("Fixed hidden characters in main.py")
