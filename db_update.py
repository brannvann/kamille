#!/usr/bin/env python3

import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog as fd
import os
import yaml
import json
import re
from db_conn import db_conn

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None
        self.widget.bind('<Enter>', self.show)
        self.widget.bind('<Leave>', self.hide)

    def show(self, event=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f'+{x}+{y}')
        label = ttk.Label(self.tip, text=self.text, padding=5, relief='solid')
        label.pack()

    def hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None

class DbUpdater(tk.Toplevel):
    settings = {
        'workdir' : '/home',
        'preset' : '',
        'geometry' : '800x600',
    }
    settings_fname = 'settings_db_update.json'
    presets = {}

    def __init__(self, master=None, dirpath = None):
        super().__init__(master)
        self.protocol('WM_DELETE_WINDOW', self.onClose)
        self.LoadSettings()
        self.conn = db_conn(dbname='oldsport.db')
        if dirpath:
            self.settings['workdir']=dirpath
        self.title('Добавить файлы')
        geometry = self.settings.get('geometry', '800x600')
        self.geometry(geometry)
        self.BuildGUI()
        if sash := self.settings.get('sash'):
            self.after(300, lambda: self.paned.sash_place(0, sash, 0))
        self.loadPresets()
        self.InitGUI()

    def onClose(self):
        self.settings['geometry'] = self.geometry()
        self.settings['sash'] = self.paned.sash_coord(0)[0]
        self.SaveSetting()
        self.destroy() 

    def BuildGUI(self):
        self.paned = tk.PanedWindow(self, orient=tk.HORIZONTAL, )
        self.paned.pack(fill=tk.BOTH, expand=True)
        self.leftFrame = ttk.Frame(self.paned, padding=5)
        self.rightFrame = ttk.Frame(self.paned, padding=10)
        self.paned.add(self.leftFrame)
        self.paned.add(self.rightFrame)

        # левая панель
        self.leftFrame.columnconfigure(0, weight=1)
        self.leftFrame.rowconfigure(0, weight=0)
        self.leftFrame.rowconfigure(1, weight=1)

        # Поле ввода каталога
        self.dirName = tk.StringVar()
        self.dirEntry = ttk.Entry( self.leftFrame, textvariable=self.dirName )
        self.dirEntry.grid( row=0, column=0, sticky='we', padx=(0, 3))

        # Кнопка выбора каталога
        self.dirBtn = ttk.Button(self.leftFrame, text='...', width=4, command=self.selectDirectory)
        self.dirBtn.grid(row=0, column=1,sticky=tk.E)
        
        # список файлов
        self.fileListFrame = ttk.Frame(self.leftFrame)
        self.fileListFrame.grid(row=1, column=0, columnspan=2, sticky='nsew')
        self.fileList = tk.Listbox(self.fileListFrame, selectmode=tk.EXTENDED)
        self.fileList.pack(side='left', fill='both', expand=True)
        self.fileList.bind('<<ListboxSelect>>', self.onFileSelected)
        self.fileList.bind('<Delete>', self.removeFiles)
        self.fileList.bind('<Control-a>', self.selectAllFiles)
        self.fileScrollbar = ttk.Scrollbar(self.fileListFrame, orient='vertical', command=self.fileList.yview)
        self.fileScrollbar.pack(side='right', fill='y')
        self.fileList.configure(yscrollcommand=self.fileScrollbar.set)

        # кнопки под списком
        self.buttonsFrame = ttk.Frame(self.leftFrame)
        self.buttonsFrame.grid(row=2, column=0, columnspan=2, sticky='ew', pady=(5, 0))
        self.removeBtn = ttk.Button(self.buttonsFrame, text='Удалить из списка', command=self.removeFiles)
        self.addSelectedBtn = ttk.Button(self.buttonsFrame, text='Добавить в базу выбранное', command=self.addSelectedFiles)
        self.removeAllBtn = ttk.Button(self.buttonsFrame, text='Очистить список', command=self.removeAllFiles)
        self.addAllBtn = ttk.Button(self.buttonsFrame, text='Добавить в базу всё', command=self.addAllFiles)
        self.removeBtn.pack(side='left', fill='x', expand=True, padx=(0, 3))
        self.removeAllBtn.pack(side='left', fill='x', expand=True, padx=3)
        self.addSelectedBtn.pack(side='left', fill='x', expand=True, padx=3)
        self.addAllBtn.pack(side='left', fill='x', expand=True, padx=(3, 0))

        # Правая панель
        self.rightFrame.columnconfigure(0, weight=0)
        self.rightFrame.columnconfigure(1, weight=0)
        self.rightFrame.columnconfigure(2, weight=0)
        self.rightFrame.columnconfigure(3, weight=1)
        self.rightFrame.columnconfigure(4, weight=1)

        # Выбор пресета
        self.preset = tk.StringVar()
        self.presetLabel = ttk.Label(self.rightFrame, text='Пресеты')
        self.presetLabel.grid(row=0, column=0, sticky='e', padx=(0, 5), pady=(0, 10))
        self.presetCombo = ttk.Combobox(self.rightFrame, textvariable=self.preset, state='readonly', width=25)
        self.presetCombo.grid(row=0, column=3, columnspan=2, sticky='ew', pady=(0, 10))
        self.presetCombo.bind('<<ComboboxSelected>>', self.onPresetChanged)

        # Поля
        self.fields = ['Название', 'год', 'месяц', 'день', 'номер', 'сквозной номер', 'расширение']
        self.fieldVars = {}
        self.checkVars = {}
        self.fieldPreviewVars = {}

        self.style = ttk.Style()
        self.style.configure('Active.TLabel', font=('TkDefaultFont', 9, 'bold'), foreground='black')
        self.style.configure('Inactive.TLabel', font=('TkDefaultFont', 9, 'normal'), foreground='gray')
        for row, name in enumerate(self.fields, start=1):
            self.checkVars[name] = tk.BooleanVar(value=True)
            self.fieldVars[name] = tk.StringVar()

            # Название поля
            label = ttk.Label(self.rightFrame, text=name)
            label.grid(row=row, column=0, sticky='e', padx=(0, 5), pady=3)

            # Чекбокс
            check = ttk.Checkbutton(self.rightFrame, text='', variable=self.checkVars[name])
            check.grid(row=row, column=1, sticky='w', padx=(8, 0), pady=3)
            reLabel = ttk.Label(self.rightFrame, text='re', style='Active.TLabel')
            reLabel.grid(row=row, column=2, sticky='w', padx=(0, 8), pady=3)
            ToolTip(check, 'Использовать регулярное выражение')
            self.checkVars[name].trace_add('write', lambda *args, var=self.checkVars[name], lbl=reLabel: self.updateLabelStyle(var, lbl))

            # Поле ввода
            entry = ttk.Entry(self.rightFrame, textvariable=self.fieldVars[name])
            entry.grid(row=row, column=3, sticky='ew', pady=3)

            # Превью результата
            self.fieldPreviewVars[name] = tk.StringVar()
            entry = ttk.Entry(self.rightFrame, textvariable=self.fieldPreviewVars[name], state='readonly')
            entry.grid(row=row, column=4, sticky='ew', pady=3)
        pass

        # текстовое поле для сообщений
        self.debugFrame = ttk.Frame(self.rightFrame)
        self.debugFrame.grid(row=10, column=0, columnspan=5, sticky='nsew', pady=(15, 0))
        self.debugText = tk.Text(self.debugFrame, height=8, wrap='word', state='disabled')
        self.debugText.pack(side='left', fill='both', expand=True)
        self.debugScrollbar = ttk.Scrollbar(self.debugFrame, orient='vertical', command=self.debugText.yview)
        self.debugScrollbar.pack(side='right', fill='y')
        self.debugText.configure(yscrollcommand=self.debugScrollbar.set)
        
        self.rightFrame.rowconfigure(10, weight=1)
        self.rightFrame.columnconfigure(3, weight=1)
        return

    def InitGUI(self):
        self.loadPresets()
        if dirpath := self.settings.get('workdir', ''):
            if dirpath != '/home':
                self.dirName.set(dirpath)
                self.ProcessDir(dirpath)
            pass
        pass
        self.updateButtonsState()
        return

    def updateLabelStyle(self, var, lbl):
        # Изменение оформления метки при переключении чекбокса
        if var.get():
            lbl.configure(style='Active.TLabel')
        else:
            lbl.configure(style='Inactive.TLabel')
        return

    def loadPresets(self, filename:str="presets.yaml"):
        with open(filename, 'r', encoding='utf-8') as file:
            self.presets = yaml.safe_load(file)
        presets_names = list(self.presets)
        self.presetCombo['values'] = presets_names
        savedPreset = self.settings.get('preset', '')
        if savedPreset in presets_names:
            self.presetCombo.set(savedPreset)
        elif presets_names:
            self.presetCombo.current(0)
        else:
            self.presetCombo.set('')
        #self.presetCombo.current(0)
        self.onPresetChanged()
        return

    def onPresetChanged(self, event = None):
        presetName = self.presetCombo.get()
        self.settings['preset'] = presetName
        preset = self.presets.get(presetName, {})
        for name in self.fields:
            field = preset.get(name, {})
            self.fieldVars[name].set(field.get('value', ''))
            self.checkVars[name].set(field.get('regexp', False))
        pass
        return

    def selectDirectory(self):
        if dirpath := fd.askdirectory(title='каталог pdf', initialdir=(self.settings['workdir'])):
            self.dirName.set(dirpath)
            self.settings['workdir'] = dirpath
            #self.fileList.delete(0, tk.END)
            self.ProcessDir(dirpath)
            self.SaveSetting()  
        pass
        return

    def ProcessDir(self, dirpath):
        for root, dirs, files in os.walk(dirpath):
            for fname in files:
                fext = fname.split('.')[-1]
                if fext.lower() in ['pdf', 'djvu']: 
                    fpath = os.path.join(root, fname)
                    self.fileList.insert(tk.END, fpath)
                    if self.conn.isIssueSaved(fpath):
                        index = self.fileList.size() - 1
                        self.fileList.itemconfig(index, background='lightgreen')
                    pass
                pass
            pass
            for subdir in dirs:
                self.ProcessDir(subdir)
            pass
        pass
        return

    def onFileSelected(self, event=None):
        self.updateButtonsState()
        self.UpdatePreview()

    def updateButtonsState(self, event=None):
        hasFiles = self.fileList.size() > 0
        hasSelection = bool(self.fileList.curselection())
        self.removeBtn.configure(state='normal' if hasSelection else 'disabled')
        self.removeAllBtn.configure(state='normal' if hasFiles else 'disabled')
        self.addSelectedBtn.configure(state='normal' if hasSelection else 'disabled')
        self.addAllBtn.configure(state='normal' if hasFiles else 'disabled')

    def removeFiles(self, event=None):
        selection = self.fileList.curselection()
        for index in reversed(selection):
            self.fileList.delete(index)
        self.updateButtonsState() 

    def removeAllFiles(self, event=None):
        self.fileList.delete(0, tk.END)

    def selectAllFiles(self, event=None):
        self.fileList.selection_set(0, tk.END)
        return 'break'

    def addSelectedFiles(self):
        selection = self.fileList.curselection()
        files = [self.fileList.get(i) for i in selection]
        self.saveFiles(files)
        return

    def addAllFiles(self):
        files = self.fileList.get(0, tk.END)
        self.saveFiles(files)
        return

    def saveFiles(self, files):
        if self.conn:
            for f in files:
                self.textLog(f"сохраняю {f}")    
                issue = {}
                issue['path'] = f
                filename = f.split('/')[-1]
                issue['filename'] = filename
                issue['name'] = self.getIssueParameter(filename, 'Название')
                issue['year'] = self.getIssueParameter(filename, 'год')
                issue['month'] = self.getIssueParameter(filename, 'месяц')
                issue['day'] = self.getIssueParameter(filename, 'день')
                issue['number'] = self.getIssueParameter(filename, 'номер')
                issue['number2'] = self.getIssueParameter(filename, 'сквозной номер')
                issue['ext'] = self.getIssueParameter(filename, 'расширение')
                filesize = os.path.getsize(f)
                issue['filesize'] = filesize 
                self.conn.saveIssue(issue) 
            pass
        self.conn.commit()
        pass
        return

    def getIssueParameter(self, filename, fieldname) -> str | None:
        value = self.fieldVars[fieldname].get()
        if isrex := self.checkVars[fieldname].get():
            match = re.search(value, filename)
            value = match.group(1) if match else ''    
        pass
        return value

    def UpdatePreview(self):
        index = 0
        if selection := self.fileList.curselection():
            index = selection[0]
        filename = self.fileList.get(index).split('/')[-1] # if index < len(self.fileList) else ''
        for name in self.fields:
            field_value = self.getIssueParameter(filename, name)
            self.fieldPreviewVars[name].set(field_value)
        pass
        return

    def SaveSetting(self):
        with open(self.settings_fname, 'w') as ofs:
            json.dump(self.settings, ofs)
        pass
    
    def LoadSettings(self)->bool:
        try:
            with open(self.settings_fname, "r") as ifs:
                self.settings = json.load(ifs)
        except:
            print(f"cannot read settings")
            return False
        return True

    def textLog(self, message):
        self.debugText.configure(state='normal')
        self.debugText.insert(tk.END, str(message) + '\n')
        self.debugText.see(tk.END)
        self.debugText.configure(state='disabled')

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    dialog = DbUpdater(root)
    root.mainloop()