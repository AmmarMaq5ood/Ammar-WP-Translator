import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import re
import datetime
import threading
import struct
try:
    from deep_translator import GoogleTranslator
    HAS_TRANSLATOR = True
except ImportError:
    HAS_TRANSLATOR = False

class WPTranslationScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ammar WP Translator")
        self.root.geometry("1000x700")
        
        # Apply Theme
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure Colors/Fonts
        self.style.configure("Treeview", rowheight=25, font=('Segoe UI', 10))
        self.style.configure("Treeview.Heading", font=('Segoe UI', 10, 'bold'))
        self.style.configure("TButton", font=('Segoe UI', 10), padding=5)
        self.style.configure("TLabel", font=('Segoe UI', 10))
        self.style.configure("Header.TLabel", font=('Segoe UI', 12, 'bold'))

        self.catalog = {}
        self.folder_path = ""
        
        # Common WP Locales
        self.locales = {
            'English (US)': 'en_US',
            'English (UK)': 'en_GB',
            'Arabic': 'ar',
            'Hindi': 'hi_IN',
            'French (France)': 'fr_FR',
            'Spanish (Spain)': 'es_ES',
            'German (Germany)': 'de_DE',
            'Italian (Italy)': 'it_IT',
            'Portuguese (Brazil)': 'pt_BR',
            'Russian (Russia)': 'ru_RU',
            'Japanese (Japan)': 'ja',
            'Chinese (China)': 'zh_CN',
            'Dutch (Netherlands)': 'nl_NL',
            'Polish (Poland)': 'pl_PL',
            'Turkish (Turkey)': 'tr_TR',
        }

        # Main Layout
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Top Control Panel ---
        control_frame = ttk.LabelFrame(main_frame, text="Actions", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        self.btn_select = ttk.Button(control_frame, text="📂 Select Folder", command=self.select_folder)
        self.btn_select.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_export_pot = ttk.Button(control_frame, text="💾 Export POT", command=self.export_pot, state=tk.DISABLED)
        self.btn_export_pot.pack(side=tk.LEFT, padx=(0, 10))
        
        # Language Selection
        ttk.Label(control_frame, text="Target Language:").pack(side=tk.LEFT, padx=(10, 5))
        self.cmb_lang = ttk.Combobox(control_frame, values=list(self.locales.keys()), state="readonly", width=20)
        self.cmb_lang.pack(side=tk.LEFT, padx=(0, 10))
        self.cmb_lang.set("French (France)")

        # Auto-Translate Checkbox
        self.var_auto_translate = tk.BooleanVar()
        self.chk_auto = ttk.Checkbutton(control_frame, text="Auto-Translate", variable=self.var_auto_translate)
        self.chk_auto.pack(side=tk.LEFT, padx=(10, 10))
        if not HAS_TRANSLATOR:
            self.chk_auto.config(state=tk.DISABLED, text="Auto-Translate (Install deep-translator)")

        self.btn_export_lang = ttk.Button(control_frame, text="🌍 Generate PO/MO", command=self.start_export_language, state=tk.DISABLED)
        self.btn_export_lang.pack(side=tk.LEFT)

        # Path Label
        self.lbl_path = ttk.Label(control_frame, text="No folder selected", foreground="gray")
        self.lbl_path.pack(side=tk.LEFT, padx=20)

        # --- Results Area ---
        results_frame = ttk.Frame(main_frame)
        results_frame.pack(fill=tk.BOTH, expand=True)

        # Treeview
        columns = ("String", "Context", "Plural", "References")
        self.tree = ttk.Treeview(results_frame, columns=columns, show="headings", selectmode="extended")
        
        self.tree.heading("String", text="MsgID")
        self.tree.heading("Context", text="Context")
        self.tree.heading("Plural", text="Plural")
        self.tree.heading("References", text="References")
        
        self.tree.column("String", width=400, anchor=tk.W)
        self.tree.column("Context", width=100, anchor=tk.W)
        self.tree.column("Plural", width=150, anchor=tk.W)
        self.tree.column("References", width=250, anchor=tk.W)
        
        scrollbar_y = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar_y.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Bottom Panel (Status & Progress) ---
        bottom_frame = ttk.Frame(main_frame, padding=(0, 10, 0, 0))
        bottom_frame.pack(fill=tk.X)

        self.lbl_status = ttk.Label(bottom_frame, text="Ready")
        self.lbl_status.pack(side=tk.LEFT)

        self.progress = ttk.Progressbar(bottom_frame, mode='indeterminate')
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

        # --- Summary Panel ---
        self.summary_frame = ttk.LabelFrame(main_frame, text="Summary", padding="10")
        self.summary_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.lbl_summary = ttk.Label(self.summary_frame, text="Files Scanned: 0 | Strings Found: 0")
        self.lbl_summary.pack(anchor=tk.W)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path = folder
            self.lbl_path.config(text=folder, foreground="black")
            threading.Thread(target=self.run_scan, args=(folder,), daemon=True).start()

    def run_scan(self, folder_path):
        self.root.after(0, self.start_loading)
        
        catalog = {}
        files_scanned = 0
        
        qs = r"(?P<q{i}>['\"])(?P<s{i}>.*?)(?<!\\)(?P=q{i})"
        patterns = [
            (re.compile(r"\b(?:_n|_n_noop)\s*\(\s*" + qs.format(i=1) + r"\s*,\s*" + qs.format(i=2) + r".*?\)", re.DOTALL), 'n'),
            (re.compile(r"\b(?:_nx|_nx_noop)\s*\(\s*" + qs.format(i=1) + r"\s*,\s*" + qs.format(i=2) + r".*?,\s*" + qs.format(i=3) + r".*?\)", re.DOTALL), 'nx'),
            (re.compile(r"\b(?:_x|_ex|esc_html_x|esc_attr_x)\s*\(\s*" + qs.format(i=1) + r"\s*,\s*" + qs.format(i=2) + r".*?\)", re.DOTALL), 'x'),
            (re.compile(r"\b(?:__|esc_attr__|esc_html__|esc_attr_e|esc_html_e|_e)\s*\(\s*" + qs.format(i=1) + r".*?\)", re.DOTALL), '_'),
        ]

        try:
            for root_dir, _, files in os.walk(folder_path):
                for file in files:
                    if file.endswith(".php"):
                        files_scanned += 1
                        file_path = os.path.join(root_dir, file)
                        rel_path = os.path.relpath(file_path, folder_path).replace("\\", "/")
                        
                        try:
                            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                                content = f.read()
                                for pat, type_ in patterns:
                                    for match in pat.finditer(content):
                                        msgid, msgctxt, msgid_plural = "", "", ""
                                        line_num = content.count('\n', 0, match.start()) + 1
                                        ref = f"{rel_path}:{line_num}"

                                        if type_ == 'n':
                                            msgid, msgid_plural = match.group('s1'), match.group('s2')
                                        elif type_ == 'nx':
                                            msgid, msgid_plural, msgctxt = match.group('s1'), match.group('s2'), match.group('s3')
                                        elif type_ == 'x':
                                            msgid, msgctxt = match.group('s1'), match.group('s2')
                                        elif type_ == '_':
                                            msgid = match.group('s1')
                                        
                                        msgid = self.clean_str(msgid)
                                        msgctxt = self.clean_str(msgctxt)
                                        msgid_plural = self.clean_str(msgid_plural)
                                        
                                        key = (msgid, msgctxt)
                                        if key not in catalog:
                                            catalog[key] = {'plural': msgid_plural, 'references': []}
                                        if ref not in catalog[key]['references']:
                                            catalog[key]['references'].append(ref)
                        except Exception:
                            pass
        except Exception as e:
            print(f"Scan error: {e}")

        self.root.after(0, lambda: self.finish_scan(catalog, files_scanned))

    def start_loading(self):
        self.progress.config(mode='indeterminate')
        self.progress.start(10)
        self.lbl_status.config(text="Scanning...")
        self.btn_select.config(state=tk.DISABLED)
        self.btn_export_pot.config(state=tk.DISABLED)
        self.btn_export_lang.config(state=tk.DISABLED)
        self.tree.delete(*self.tree.get_children())

    def finish_scan(self, catalog, files_count):
        self.catalog = catalog
        self.progress.stop()
        self.btn_select.config(state=tk.NORMAL)
        self.btn_export_pot.config(state=tk.NORMAL)
        self.btn_export_lang.config(state=tk.NORMAL)
        
        count_strings = len(catalog)
        self.lbl_status.config(text="Scan Complete")
        self.lbl_summary.config(text=f"Files Scanned: {files_count} | Unique Strings Found: {count_strings}")

        for (msgid, msgctxt), data in catalog.items():
            refs = ", ".join(data['references'])
            self.tree.insert("", tk.END, values=(msgid, msgctxt, data['plural'], refs))

    def clean_str(self, s):
        if not s: return ""
        return s.replace(r"\'", "'").replace(r'\"', '"')

    def export_pot(self):
        if not self.catalog: return
        file_path = filedialog.asksaveasfilename(defaultextension=".pot", filetypes=[("POT Files", "*.pot")])
        if not file_path: return
        self.write_po_file(file_path, is_pot=True)

    def start_export_language(self):
        if not self.catalog: return
        
        lang_name = self.cmb_lang.get()
        lang_code = self.locales.get(lang_name, 'en_US')
        
        save_dir = filedialog.askdirectory(title="Select Folder to Save Language Files")
        if not save_dir: return
        
        # Disable UI
        self.btn_export_lang.config(state=tk.DISABLED)
        self.progress.config(mode='determinate', maximum=len(self.catalog))
        self.progress['value'] = 0
        self.lbl_status.config(text=f"Generating files for {lang_name}...")
        
        threading.Thread(target=self.run_export_language, args=(save_dir, lang_code), daemon=True).start()

    def run_export_language(self, save_dir, lang_code):
        po_path = os.path.join(save_dir, f"{lang_code}.po")
        mo_path = os.path.join(save_dir, f"{lang_code}.mo")
        
        try:
            # Prepare translations
            translations = {} # key: (msgid, msgctxt), value: (trans_str, trans_plural)
            
            do_translate = self.var_auto_translate.get() and HAS_TRANSLATOR
            
            if do_translate:
                try:
                    target_lang = lang_code.split('_')[0]
                    translator = GoogleTranslator(source='auto', target=target_lang)
                    
                    # Test connection
                    translator.translate("hello")
                    
                    # Prepare all texts to translate
                    # We need to map them back later. 
                    # Structure: list of (key, type, text) where type is 'msgid' or 'plural'
                    to_translate = []
                    
                    for key, data in self.catalog.items():
                        msgid, msgctxt = key
                        if msgid:
                            to_translate.append((key, 'msgid', msgid))
                        if data['plural']:
                            to_translate.append((key, 'plural', data['plural']))
                    
                    # Concurrent Batch Processing
                    import concurrent.futures
                    
                    BATCH_SIZE = 20 # Smaller batches, but parallel
                    MAX_WORKERS = 10 # 10 threads
                    
                    total_items = len(to_translate)
                    processed_count = 0
                    temp_results = {}
                    
                    # Create batches
                    batches = []
                    for i in range(0, total_items, BATCH_SIZE):
                        batches.append(to_translate[i:i+BATCH_SIZE])
                    
                    def process_batch(batch):
                        texts = [item[2] for item in batch]
                        results = []
                        try:
                            # Create a new translator instance per thread to be safe
                            t = GoogleTranslator(source='auto', target=target_lang)
                            translated = t.translate_batch(texts)
                            return (batch, translated)
                        except Exception as e:
                            print(f"Batch error: {e}")
                            return (batch, None)

                    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                        futures = [executor.submit(process_batch, b) for b in batches]
                        
                        for future in concurrent.futures.as_completed(futures):
                            batch, translated_texts = future.result()
                            
                            if translated_texts:
                                for j, (key, type_, original) in enumerate(batch):
                                    trans = translated_texts[j]
                                    if key not in temp_results:
                                        temp_results[key] = {'msgid': "", 'plural': ""}
                                    temp_results[key][type_] = trans
                            
                            processed_count += len(batch)
                            progress_val = int((processed_count / total_items) * len(self.catalog))
                            self.root.after(0, lambda c=progress_val: self.update_progress(c))
                    
                    # Move results to translations dict
                    for key, res in temp_results.items():
                        translations[key] = (res['msgid'], res['plural'])
                        
                except Exception as e:
                    print(f"Auto-translation failed: {e}")
                    self.root.after(0, lambda: messagebox.showwarning("Auto-Translate Failed", 
                        "Could not connect to translation service.\nCheck your internet connection.\n\nFiles will be generated without translations."))
            else:
                self.root.after(0, lambda: self.update_progress(len(self.catalog)))

            # Write PO
            self.write_po_file(po_path, is_pot=False, lang_code=lang_code, translations=translations)
            
            # Write MO
            self.write_mo_file(mo_path, translations=translations)
            
            self.root.after(0, lambda: messagebox.showinfo("Success", f"Generated:\n{po_path}\n{mo_path}"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to generate files: {e}"))
        
        self.root.after(0, self.finish_export)

    def update_progress(self, val):
        self.progress['value'] = val
        self.lbl_status.config(text=f"Translating... {val}/{len(self.catalog)}")

    def finish_export(self):
        self.btn_export_lang.config(state=tk.NORMAL)
        self.progress.stop()
        self.progress.config(mode='indeterminate')
        self.lbl_status.config(text="Ready")

    def write_po_file(self, file_path, is_pot=True, lang_code="", translations=None):
        if translations is None: translations = {}
        
        with open(file_path, "w", encoding="utf-8") as f:
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M%z")
            f.write(f'msgid ""\nmsgstr ""\n')
            f.write(f'"Project-Id-Version: WP Translation Scanner\\n"\n')
            f.write(f'"POT-Creation-Date: {now}\\n"\n')
            if not is_pot:
                f.write(f'"PO-Revision-Date: {now}\\n"\n')
                f.write(f'"Language: {lang_code}\\n"\n')
            f.write(f'"MIME-Version: 1.0\\n"\n')
            f.write(f'"Content-Type: text/plain; charset=UTF-8\\n"\n')
            f.write(f'"Content-Transfer-Encoding: 8bit\\n"\n')
            f.write(f'"X-Generator: WP Translation Scanner\\n"\n\n')
            
            for (msgid, msgctxt), data in self.catalog.items():
                for ref in data['references']: f.write(f'#: {ref}\n')
                if msgctxt: f.write(f'msgctxt "{msgctxt}"\n')
                f.write(f'msgid "{msgid}"\n')
                
                trans_str, trans_plural = translations.get((msgid, msgctxt), ("", ""))
                
                if data['plural']:
                    f.write(f'msgid_plural "{data["plural"]}"\n')
                    f.write(f'msgstr[0] "{trans_str}"\n')
                    f.write(f'msgstr[1] "{trans_plural}"\n\n')
                else:
                    f.write(f'msgstr "{trans_str}"\n\n')

    def write_mo_file(self, file_path, translations=None):
        if translations is None: translations = {}
        
        strings = []
        for (msgid, msgctxt), data in self.catalog.items():
            if msgctxt:
                orig = f"{msgctxt}\x04{msgid}"
            else:
                orig = msgid
            
            if data['plural']:
                orig += f"\x00{data['plural']}"
            
            trans_str, trans_plural = translations.get((msgid, msgctxt), ("", ""))
            
            if data['plural']:
                # MO expects N null-separated strings for plurals
                # If we have a translation, we use it. 
                # Note: This simple logic puts trans_str in [0] and trans_plural in [1]
                # Real plural rules are complex, but this suffices for simple 2-form languages.
                trans = f"{trans_str}\x00{trans_plural}"
            else:
                trans = trans_str
            
            strings.append((orig.encode('utf-8'), trans.encode('utf-8')))

        strings.sort()
        
        num_strings = len(strings)
        header_size = 28
        table_size = num_strings * 8
        
        orig_table_offset = header_size
        trans_table_offset = header_size + table_size
        data_offset = header_size + (table_size * 2)
        
        orig_table = []
        trans_table = []
        data_block = bytearray()
        
        for orig, trans in strings:
            orig_len = len(orig)
            orig_off = data_offset + len(data_block)
            orig_table.append((orig_len, orig_off))
            data_block.extend(orig)
            data_block.extend(b'\x00')
            
            trans_len = len(trans)
            trans_off = data_offset + len(data_block)
            trans_table.append((trans_len, trans_off))
            data_block.extend(trans)
            data_block.extend(b'\x00')

        with open(file_path, "wb") as f:
            f.write(struct.pack('<I', 0x950412de))
            f.write(struct.pack('<I', 0))
            f.write(struct.pack('<I', num_strings))
            f.write(struct.pack('<I', orig_table_offset))
            f.write(struct.pack('<I', trans_table_offset))
            f.write(struct.pack('<I', 0))
            f.write(struct.pack('<I', 0))
            for l, o in orig_table: f.write(struct.pack('<II', l, o))
            for l, o in trans_table: f.write(struct.pack('<II', l, o))
            f.write(data_block)

if __name__ == "__main__":
    root = tk.Tk()
    app = WPTranslationScannerApp(root)
    root.mainloop()
