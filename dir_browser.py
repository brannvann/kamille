import tkinter as tk
import tkinter.filedialog as fd
import tkinter.messagebox as mb
import os
import json
import subprocess
import tkinter.ttk as ttk
from issue_info import getIssueInfo
from db_conn import db_conn
from table_view import createIssueTable, addIssueToTable

class DirBrowser(ttk.Frame):
    settings = {
        'workdir' : '/home',
        'column_width' : []
    }
    settings_fname = 'settings_dir_browser.json'
    conn = None

    def __init__(self, master = None, conn:db_conn = None, *, border = "", borderwidth = "", class_ = "", cursor = "", height = 0, 
                 name = "", padding = "", relief = "", style = "", takefocus = "", width = 0):
        super().__init__(master, border=border, borderwidth=borderwidth, class_=class_, cursor=cursor, height=height, 
                         name=name, padding=padding, relief=relief, style=style, takefocus=takefocus, width=width)
        self.conn = conn
        self.LoadSettings()
        self.BuildGUI()
        if 'workdir' in self.settings.keys() :
            self.ProcessFolder(self.settings['workdir'])            
        pass
    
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

    def BuildGUI(self):
        self.rowconfigure(0,weight=0)
        self.rowconfigure(1,weight=1)
        self.columnconfigure(0,weight=0)
        self.columnconfigure(1,weight=1)
        self.columnconfigure(2,weight=0)
        self.browse = tk.Button(self, text='открыть каталог', command=self.BrowseFolder)
        self.folder = tk.Entry(self)
        self.add2db = tk.Button(self, text='сохранить в базу', command=self.SaveFolder)
        self.browse.grid(row=0, column=0, sticky=tk.W)
        self.folder.grid(row=0, column=1, sticky=tk.W+tk.E)
        self.add2db.grid(row=0, column=2, sticky=tk.E)
        self.treew = createIssueTable(self, self.settings)
        self.treew.grid(row=1, column=0, columnspan=3, sticky='nswe')

    def onTableClick(self, event):
        curitem = self.treew.focus()
        fpath = self.treew.item(curitem)['values'][-1]
        subprocess.call(('xdg-open', fpath))
        pass

    def onTableBtnRelease(self, event):
        cols = [self.treew.column(f'#{indx}','width') for indx in range(1,9)]
        self.settings['column_width'] = cols
        self.SaveSetting()

    def BrowseFolder(self):
        if dirpath := fd.askdirectory(title='каталог с pdf', initialdir=(self.settings['workdir'])):
            self.ProcessFolder(dirpath=dirpath)
            self.SaveSetting()
        return
    
    def SaveFolder(self):
        if dirpath := fd.askdirectory(title='каталог с pdf', initialdir=(self.settings['workdir'])):
            self.ProcessFolder(dirpath=dirpath, autosave=True)
            self.SaveSetting()
        return
    
    def ProcessFolder(self, dirpath, autosave=False):
        self.folder.delete(0,tk.END)
        self.folder.insert(0,dirpath)
        self.settings['workdir'] = dirpath
        self.treew.delete(*self.treew.get_children())
        for root, dirs, files in os.walk(dirpath):
            for fname in files:
                fpath = os.path.join(root, fname)
                issue = getIssueInfo(fname, fpath)
                if autosave:
                    self.conn.saveIssue(issue)
                addIssueToTable(self.treew, issue)
            pass
        pass
        if autosave:
            self.conn.commit()
        return