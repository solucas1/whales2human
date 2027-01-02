"""#5631: does every quoted phrase and every number of the summary stand in a page that it links on the same line?

  python3 -I quotes.py GIT_CLONE MAIN_COMMIT PR_COMMIT

Finding a number on a page does not prove that it is the right one for the sentence.
"""
import posixpath, re, subprocess, sys
repo, main, pr = sys.argv[1:4]
show = lambda c, p: subprocess.run(["git", "-C", repo, "show", f"{c}:{p}"], capture_output=True, text=True, check=True).stdout
text = show(pr, "theories/current/vowels-summary.md")
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s).replace("*", "").replace("`", "")).lower()
LINK = r"\]\(((?:\.\./|[\w-]+)[^)#]*\.md)"
pages = {l: norm(show(main, posixpath.normpath("theories/current/" + l))) for l in set(re.findall(LINK, text))}
quotes = lost = numbers = gone = 0
for n, line in enumerate(text.split("\n"), 1):
    links = re.findall(LINK, line)
    for q in line.split('"')[1::2]:
        q = norm(q).strip(" .,")
        if len(q) > 2:
            quotes += 1
            if not any(q in pages[l] for l in links): lost += 1; print("quote not found, line", n, q)
    links = [l for l in links if "SOURCES" not in l]
    if not links or "Left out of the table" in line or line.startswith("*Selected sources"): continue
    source = " ".join(pages[l] for l in links).replace(",", "").replace("−", "-").replace("–", "-")
    clean = re.sub(r"\[[^\]]*\]\([^)]*\)", "", line).replace(",", "")
    for x in re.findall(r"(?<![\w.-])\d*\.?\d+(?![\w]*\d)", clean):
        if len(x) > 1:
            numbers += 1
            if not re.search(r"(?<![\d.])0?" + re.escape(x.lstrip("0") if "." in x else x) + r"0?(?!\d)", source): gone += 1; print("number not found as written, line", n, x)
print(f"{len(pages)} linked pages · {quotes} quotes, {lost} not found · {numbers} numbers of two or more digits, {gone} not found as written")
