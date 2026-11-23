import tkinter as tk
import tkinter.ttk as ttk

# создать таблицу номеров газет, журналов и пр. 
def createIssueTable(master, settings):
    columns = ("#1", "#2", "#3", "#4", "#5", "#6","#7", "#8", "#9")
    treew = ttk.Treeview(master, show='headings', columns=columns)
    treew.heading("#1", text = 'Название')
    treew.heading("#2", text = 'год')
    treew.heading("#3", text = 'месяц')
    treew.heading("#4", text = 'день')
    treew.heading("#5", text = 'номер')
    treew.heading("#6", text = 'номер общ')
    treew.heading("#7", text = 'тип')
    treew.heading("#8", text = 'путь к файлу')
    treew.bind('<ButtonRelease-1>', master.onTableBtnRelease)
    #treew.bind('<Double-1>', master.onTableClick)
    if 'column_width' in settings.keys():
        cols = settings['column_width']
        for col_indx, col_width in enumerate(cols):
            treew.column(f'#{col_indx+1}', width=col_width, stretch=False)
        pass
    pass
    return treew

# добавление записи
def addIssueToTable(treew:ttk.Treeview, issue):
    if issue['ext'] in ['pdf', 'djvu', 'Djvu', 'djv', None]:
        treew.insert("", tk.END, values=(issue['name'], issue['year'], issue['month'], issue['day'], 
            issue['number'], issue['number2'], issue['ext'] or '-', issue['path']))
    else:
        print(f"file type '.{issue['ext']}' is not supported")
    pass


