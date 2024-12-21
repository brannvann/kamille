# функция возвращает информацию о номере газеты или журнала (название, год, месяц, день и пр) по имени файла
def getIssueInfo(filename:str, filepath:str):
    issue = {
        'name' : '-',
        'year' : '-',
        'month' : '-',
        'day' : '-',
        'number' : '-',
        'number2' : '-',
        'ext' : 'pdf',
        'filename' : filename,
        'path' : filepath,
        'size' : 0
    }
    isNameFound = False
    dateStringOffset = 0
    names = ['Советский спорт -', 'Советский спорт', 'Красный спорт. Приложение Фото хроника -',
             'Красный спорт -', 'Красный спорт', 'Известия спорта', 'Всевобуч и спорт', 
             'Спортивная жизнь России -', 'Физкультура и спорт -', 'Физкультура и спорт –',
             'Къ спорту','Русскiй спортъ', 'Русский спорт', 
             'Спортъ', 'Спорт' ]
    for name in names:
        if filename.find(name) == 0:
            isNameFound = True
            splitname = name.split(' ')
            dateStringOffset = len(splitname)
            issue['name'] = name.replace('-','').strip()
            if name in ('Русскiй спортъ', 'Русский спорт', 'Спортъ'):
                filename = filename.replace('.', '-', 2).replace(',','').replace('№','№ ', 1)
            if name in ('Красный спорт -', 'Красный спорт. Приложение Фото хроника -'):
                filename = filename.replace('-', '~', 1).replace('-',' № ', 1).replace('~','-')
            break
        pass
    pass
    if isNameFound:
        splitname = filename.split(' ')
        split_date = splitname[dateStringOffset].split('-')
        issue['year'] = split_date[0].split('.')[0]
        if len(split_date) > 1:
            issue['month'] = split_date[1].split('.')[0]
        if len(split_date) > 2:
            issue['day'] = split_date[2].split('.')[0]
        if('№' in filename):
            issue['number'] = filename.split('№ ')[-1].split(' ')[0].split('.')[0]
            if ('(' in filename) and (')' in filename):
                issue['number2'] = filename.split('(')[-1].split(')')[0]
            pass
        pass
        issue['ext'] = filename.split('.')[-1]
    pass
    return issue