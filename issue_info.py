def getIssueInfo(filename:str):
    issue = {
        'name' : '-',
        'year' : '-',
        'month' : '-',
        'day' : '-',
        'number' : '-',
        'number2' : '-',
        'ext' : 'pdf',
        'size' : 0
    }
    if ('Советский спорт' in filename) or ('Красный спорт' in filename) :
        splitname = filename.split(' ')
        issue['name'] = f'{splitname[0]} {splitname[1]}'
        split_date = splitname[2].split('-')
        issue['year'] = split_date[0]
        if len(split_date) > 1:
            issue['month'] = split_date[1]
        if len(split_date) > 2:
            issue['day'] = split_date[2].split('.')[0]
        # if len(splitname) > 4 :
        #     issue['number'] = splitname[4]
        #     issue['number2'] = splitname[-1].split('.')[0]
        if('№' in filename):
            issue['number'] = filename.split('№ ')[-1].split(' ')[0].split('.')[0]
            if ('(' in filename) and (')' in filename):
                issue['number2'] = filename.split('(')[-1].split(')')[0]
            pass
        pass
    pass
    return issue