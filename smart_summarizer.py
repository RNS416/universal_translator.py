import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import time, string, re
from collections import Counter
try:
    from googletrans import Translator
    _HAS_GT = True
except Exception:
    _HAS_GT = False

APP_TITLE = "Smart Class Summarizer + Tree Map"
MAX_CHARS = 5000  # Google Translate chunk limit
FONT_MONO = ("Consolas", 10)
PUNCT_TABLE = str.maketrans("", "", string.punctuation)

# ──────────────────────────────────────────────────────────────────────────────
# STOPWORDS, TEACHING_HINTS, ACTION_VERBS
STOPWORDS = set("the a an and or but if then else for of to in on at by with from up down over under is are was were be been being it its they them he she we you i me my our your their".split())
TEACHING_HINTS = {"because","therefore","thus","hence","means","is called","defined as","we use","you can","steps","first","second","next","finally","in summary","for example","for instance","tip","best practice","note that","remember","how to","why we","the goal","objective","definition","method","approach","workflow","process","architecture","algorithm","formula","equation","requirements","constraints","pitfall","common mistake","troubleshoot","exercise","assignment","homework","rubric","grading","deadline","overview","types"}
ACTION_VERBS = {"configure","install","implement","apply","derive","calculate","design","build","deploy","debug","analyze","compare","contrast","optimize","validate","test","document","explain","summarize","outline","review","plan","estimate","present"}

# ──────────────────────────────────────────────────────────────────────────────
# TEXT UTILS
def split_chunks(text, max_chars=MAX_CHARS):
    t = text.strip()
    chunks = []
    while len(t) > max_chars:
        idx = t.rfind(". ", 0, max_chars)
        if idx == -1: idx = t.rfind(" ", 0, max_chars)
        if idx == -1: idx = max_chars
        chunks.append(t[:idx].strip())
        t = t[idx:].strip()
    if t: chunks.append(t)
    return chunks

def tokenize(text):
    toks = [w.translate(PUNCT_TABLE).lower() for w in text.split()]
    return [w for w in toks if w and w not in STOPWORDS and len(w)>2]

def content_score(s):
    s_low = s.lower()
    score = 0
    for h in TEACHING_HINTS:
        if h in s_low: score+=2
    for v in ACTION_VERBS:
        if re.search(rf"\b{re.escape(v)}\b", s_low): score+=1
    toks = [w.translate(PUNCT_TABLE).lower() for w in s.split()]
    content = [w for w in toks if w and w not in STOPWORDS and not w.isdigit()]
    score += min(6, len(set(content))//2)
    return score

def split_sentences(text):
    parts = re.split(r'(?<=[.!?])\s+|\n{2,}', text.strip())
    sents = []
    for p in parts:
        sents.extend([s.strip() for s in re.split(r'\n+', p) if s.strip()])
    sents = [re.sub(r'\s+', ' ', s) for s in sents if s]
    return sents

# ──────────────────────────────────────────────────────────────────────────────
# FILE HANDLING
def ask_save_file(default_name="translation.txt"):
    fp = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text","*.txt")], initialfile=default_name)
    return fp

def append_or_new_file():
    res = messagebox.askyesnocancel("Save Translation","Append translation to existing file?\nYes: Append\nNo: New File\nCancel: Cancel Operation")
    if res is None: return None
    if res:
        fp = filedialog.askopenfilename(filetypes=[("Text","*.txt")])
        return fp
    else:
        return ask_save_file()

# ──────────────────────────────────────────────────────────────────────────────
# TRANSLATION
def translate_to_english():
    src = txt_input.get("1.0", tk.END).strip()
    if not src:
        messagebox.showwarning("Warning","Paste some text first.")
        return
    txt_translation.delete("1.0", tk.END)
    set_status("Translating...")
    chunks = split_chunks(src)
    progress["maximum"]=len(chunks)
    progress["value"]=0
    translator=None
    out=[]
    for i,ch in enumerate(chunks,1):
        piece=None
        for attempt in range(2):
            try:
                if translator is None: translator=Translator()
                res=translator.translate(ch,dest='en')
                if res and res.text:
                    piece=res.text
                    break
            except:
                time.sleep(0.3)
                translator=None
        if piece is None: piece=ch
        out.append(piece)
        progress["value"]=i
        set_status(f"Translating chunk {i}/{len(chunks)}")
    final="\n".join(out).strip()
    txt_translation.insert(tk.END, final)
    set_status("Translation complete.")

    # Ask user to save
    fp = append_or_new_file()
    if fp:
        if not os.path.exists(fp):
            with open(fp,"w",encoding="utf-8") as f:
                f.write("=== Translation ===\n"+final+"\n")
        else:
            with open(fp,"a",encoding="utf-8") as f:
                f.write(final+"\n")
        messagebox.showinfo("Saved",f"Translation saved to:\n{fp}")
        global last_file
        last_file = fp

# ──────────────────────────────────────────────────────────────────────────────
# SUMMARIZATION
def summarize_translation():
    use_file=False
    if last_file:
        use_file = messagebox.askyesno("Summarize","Use full translation from saved file?")
    if use_file:
        with open(last_file,"r",encoding="utf-8") as f:
            content = f.read()
        trans_match = re.search(r"=== Translation ===\n([\s\S]*)", content)
        text = trans_match.group(1).strip() if trans_match else ""
    else:
        text = txt_translation.get("1.0", tk.END).strip()
        if not text:
            text = simpledialog.askstring("Input","Paste your content to summarize:")
            if not text: return
    txt_summary.delete("1.0", tk.END)
    sents_all = split_sentences(text)
    scored = [(s, content_score(s)) for s in sents_all]
    scores=[sc for _,sc in scored]
    cutoff = max(3,int(sum(scores)/len(scores))) if scores else 1
    informative = [s for s,sc in scored if sc>=cutoff]
    seen=set()
    unique_informative=[]
    for s in informative:
        key = re.sub(r'\s+',' ',s.strip().lower())
        if key not in seen:
            seen.add(key)
            unique_informative.append(s)
    lines=["• "+s for s in unique_informative]
    summary_text="\n".join(lines)
    txt_summary.insert(tk.END, summary_text)
    set_status("Summary ready.")

    # Save summary
    if last_file:
        with open(last_file,"a",encoding="utf-8") as f:
            f.write("\n=== Summary ===\n"+summary_text+"\n")
        messagebox.showinfo("Saved",f"Summary appended to:\n{last_file}")

# ──────────────────────────────────────────────────────────────────────────────
# TREE MAP
def build_treemap(text, style="token"):
    lines=[ln.strip("• ").strip() for ln in text.splitlines() if ln.strip()]
    items=[{"text":ln,"tokens":set(tokenize(ln))} for ln in lines if ln]
    clusters=[]
    SIM_THRESHOLD=0.28
    for it in items:
        placed=False
        best_idx,best_sim=None,0.0
        for idx,cl in enumerate(clusters):
            centroid=set()
            for x in cl: centroid|=x["tokens"]
            sim=len(it["tokens"]&centroid)/len(it["tokens"]|centroid) if centroid else 0.0
            if sim>best_sim:
                best_sim,best_idx=sim,idx
        if best_sim>=SIM_THRESHOLD and best_idx is not None:
            clusters[best_idx].append(it)
            placed=True
        if not placed: clusters.append([it])
    treelist=[]
    for cl in clusters:
        best=max(cl,key=lambda it:len(it["tokens"]))
        parent=best["text"]
        children=[it["text"] for it in cl if it is not best]
        treelist.append((parent,children))
    # Token-based style
    if style=="token":
        ascii_tree=[parent+"\n"+"\n".join("  - "+c for c in children) for parent,children in treelist]
    else:  # Hierarchical
        ascii_tree=[]
        for i,(parent,children) in enumerate(treelist):
            prefix="└── " if i==len(treelist)-1 else "├── "
            ascii_tree.append(prefix+parent)
            for j,child in enumerate(children):
                branch="    " if i==len(treelist)-1 else "│   "
                child_prefix=branch+"└── " if j==len(children)-1 else branch+"├── "
                ascii_tree.append(child_prefix+child)
    return "\n".join(ascii_tree)

def generate_tree_map():
    text = txt_summary.get("1.0", tk.END).strip()
    if not text and last_file:
        with open(last_file,"r",encoding="utf-8") as f:
            content=f.read()
        summary_match=re.search(r"=== Summary ===\n([\s\S]*)", content)
        text = summary_match.group(1).strip() if summary_match else ""
    if not text:
        messagebox.showwarning("Warning","No summary available for tree map.")
        return
    style = tree_style_var.get()
    ascii_tree = build_treemap(text, style)
    win = tk.Toplevel(root)
    win.title("Tree Map")
    txt = scrolledtext.ScrolledText(win,wrap="word",font=FONT_MONO)
    txt.pack(fill="both",expand=True,padx=8,pady=8)
    txt.insert("1.0",ascii_tree)
    # Append to file
    if last_file:
        with open(last_file,"a",encoding="utf-8") as f:
            f.write("\n=== Tree Map ===\n"+ascii_tree+"\n")
        messagebox.showinfo("Saved",f"Tree Map appended to:\n{last_file}")
    set_status("Tree Map ready.")

# ──────────────────────────────────────────────────────────────────────────────
# GUI
import os
root = tk.Tk()
root.title(APP_TITLE)
root.geometry("1200x760")
last_file = None

def set_status(msg): status_var.set(msg); root.update_idletasks()

def reset_app():
    txt_input.delete("1.0", tk.END)
    txt_translation.delete("1.0", tk.END)
    txt_summary.delete("1.0", tk.END)
    set_status("Reset complete.")

def toggle_theme():
    mode = theme_var.get()
    bg="#222" if mode=="dark" else "#f7f7f7"
    fg="#fff" if mode=="dark" else "#000"
    for t in [txt_input,txt_translation,txt_summary]:
        t.configure(bg=bg,fg=fg,insertbackground=fg)

# Top frame
top=tk.Frame(root)
top.pack(fill="x",padx=8,pady=6)
status_var=tk.StringVar(value="Idle.")
status_lbl=tk.Label(top,textvariable=status_var)
status_lbl.pack(side="right",padx=6)

theme_var=tk.StringVar(value="light")
ttk.Radiobutton(top,text="Light Mode",variable=theme_var,value="light",command=toggle_theme).pack(side="left")
ttk.Radiobutton(top,text="Dark Mode",variable=theme_var,value="dark",command=toggle_theme).pack(side="left")

btn_frame=tk.Frame(top)
btn_frame.pack(side="left",padx=4)
ttk.Button(btn_frame,text="Translate → English",command=translate_to_english).pack(side="left",padx=4)
ttk.Button(btn_frame,text="Summarize",command=summarize_translation).pack(side="left",padx=4)
ttk.Button(btn_frame,text="Generate Tree Map",command=generate_tree_map).pack(side="left",padx=4)
ttk.Button(btn_frame,text="Reset",command=reset_app).pack(side="left",padx=4)

tree_style_var=tk.StringVar(value="token")
tree_style_frame=tk.Frame(top)
tree_style_frame.pack(side="left",padx=10)
ttk.Label(tree_style_frame,text="Tree Map Style:").pack(side="left")
ttk.Radiobutton(tree_style_frame,text="Token-based",variable=tree_style_var,value="token").pack(side="left")
ttk.Radiobutton(tree_style_frame,text="Hierarchical",variable=tree_style_var,value="hierarchical").pack(side="left")

# Main frames
main=tk.Frame(root)
main.pack(fill="both",expand=True,padx=8,pady=6)

frm_in=tk.LabelFrame(main,text="Original Text Max Character Limit 22k")
frm_in.pack(fill="both",expand=True,padx=4,pady=4)
txt_input=scrolledtext.ScrolledText(frm_in,wrap="word",height=10)
txt_input.pack(fill="both",expand=True,padx=6,pady=6)
def clear_input(event): txt_input.delete("1.0",tk.END)
txt_input.bind("<Button-3>",clear_input)

frm_tr=tk.LabelFrame(main,text="English Translation")
frm_tr.pack(fill="both",expand=True,padx=4,pady=4)
txt_translation=scrolledtext.ScrolledText(frm_tr,wrap="word",height=10,bg="#f7f8fb")
txt_translation.pack(fill="both",expand=True,padx=6,pady=6)
txt_translation.bind("<Button-3>",lambda e: txt_translation.delete("1.0",tk.END))

frm_sm=tk.LabelFrame(main,text="Summary")
frm_sm.pack(fill="both",expand=True,padx=4,pady=4)
txt_summary=scrolledtext.ScrolledText(frm_sm,wrap="word",height=10,bg="#f2fbf2")
txt_summary.pack(fill="both",expand=True,padx=6,pady=6)
txt_summary.bind("<Button-3>",lambda e: txt_summary.delete("1.0",tk.END))

progress = ttk.Progressbar(top,orient="horizontal",mode="determinate",length=260)
progress.pack(side="right",padx=8)

root.mainloop()
