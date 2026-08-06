# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

# The toc file is corrupted. Let's check if the file is clean
# Read the entire file and check for any issues at the end
lines = content.split('\n')
# Show the last 20 lines
for i, line in enumerate(lines[-20:], start=len(lines)-19):
    print(f"{i}: {line}")