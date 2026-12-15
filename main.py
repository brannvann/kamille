#!/usr/bin/env python3

import tkinter as tk
import json
import tkinter.ttk as ttk

from db_conn import db_conn
from dir_browser import DirBrowser
from db_browser import DbSqlite3Browser
from ocr_widget import OcrWidget

class NewsBrowser(tk.Tk):
    settings = {
        'wnd_width' : '1600',
        'wnd_height' : '800'
    }
    settings_fname = 'settings.json'
    def __init__(self, screenName = None, baseName = None, className = "Tk", useTk = True, sync = False, use = None):
        super().__init__(screenName, baseName, className, useTk, sync, use)
        self.title('Старости спорта')
        self.conn = db_conn(dbname='oldsport.db')
        self.LoadSettings()
        self.BuildUI()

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

    def BuildUI(self):
        w = self.settings['wnd_width']
        h = self.settings['wnd_height']
        self.geometry(f"{w}x{h}+10+10")
        self.rowconfigure(0,weight=1)
        self.columnconfigure(0,weight=1)
        self.tabs = ttk.Notebook(self, width=1280, height=960)
        self.dir_frame = DirBrowser(self.tabs, conn=self.conn)
        self.db_frame = DbSqlite3Browser(self.tabs, conn=self.conn)
        #self.ocr_frame = OcrWidget(self.tabs)
        #self.tabs.add(self.dir_frame, text="каталог", sticky='nswe')
        self.tabs.add(self.db_frame, text="База Sqlite3", sticky='nswe')
        #self.tabs.add(self.ocr_frame, text ="OCR", sticky='nswe')
        self.tabs.grid(row=0,column=0,sticky='nswe')


if __name__ == '__main__':
    app = NewsBrowser()
    app.mainloop()