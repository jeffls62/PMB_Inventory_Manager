# Finds the page of every heading in a PDF of the guide, for the table of contents.
#   python3 pagenums.py <guide.pdf> <guide.docx.toc.json> <pages.json>
import json, re, subprocess, sys
pdf, toc = sys.argv[1], json.load(open(sys.argv[2]))
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
pages = [subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), '-layout', pdf, '-'], capture_output=True, text=True).stdout for i in range(1, n + 1)]
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
out, start, missing = {}, 1, []
for level, num, title, anchor in toc:
    want = re.compile(r'^\s*' + re.escape(num) + r'\s+' + re.escape(norm(title)[:28]), re.M)
    for i in range(start, n):
        if want.search('\n'.join(norm(l) for l in pages[i].splitlines())):
            out[anchor] = i + 1
            start = i
            break
    else:
        missing.append((num, title))
json.dump(out, open(sys.argv[3], 'w'))
print(len(out), 'found; missing:', missing)
