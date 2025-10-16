import os,time,shutil,sys,json

def getDesktopPath(): #取得桌面路徑
	desktop = os.path.join(os.environ["HOMEDRIVE"], os.environ["HOMEPATH"], "Desktop")
	return desktop

def getFile(path): #取得檔案名稱與路徑
    allFiles={}
    try:
        scanAll=os.listdir(path)
    except:
        print('檔案路徑錯誤!')
        sys.exit()
    for x in scanAll:
        fullPath=os.path.join(path,x)
        allFiles.setdefault(x,fullPath) #建立檔案名稱與對應路徑的dict
    return allFiles

#定義變數區
createName='Old Files' #舊檔案放置處資料夾名稱
days=7 #超過幾天的檔案要刪除
output={} #輸出json

#刪除舊有檔案(移動至資料夾後超過天數仍未修改過)
if os.path.exists('oldFiles.json'):
    with open('oldFiles.json','r',encoding='utf8') as f:    
        readData=json.load(f)
        delete=[]
        isDel=False
        for path,mtime in readData.items():
            if time.time()-mtime>(days*86400):
                isDel=True
                os.remove(path) #刪除過舊檔案
                delete.append(path)
        for path in delete:
            del readData[path] #將過舊檔案從dict中去除
        output.update(readData)
        if isDel:
            print('已刪除過久之舊有檔案。')

#輸入路徑
select=input('請輸入要整理的資料夾路徑 (輸入0為桌面路徑)：')
if select=='0':
    dirPath=getDesktopPath() 
else:
    dirPath=select
allFiles=getFile(dirPath)

#展示檔案
fileKeys={}
print('以下為該資料夾中所有檔案(預設捷徑檔皆不刪除)：')
i=1
for key in allFiles: #列出除了捷徑檔的所有檔案
    if os.path.splitext(key)[1]!='.lnk' and key!=createName:
        fileKeys.setdefault(i,key)
        print(str(i)+' -> '+key)
        i+=1
#輸入欲保留檔案編號
remain=[]
while True:
    select=input('請輸入要保留的檔案編號(一次一個，輸入0結束)：')
    try:
        if int(select)<0 or int(select)>i: #防止惡意輸入導致程式崩潰
            print('請不要亂輸入!')
            continue
    except ValueError:
        print('不要亂輸入，請輸入數字!')
        sys.exit()
    if select=='0': break
    remain.append(fileKeys[int(select)])
#移動檔案
with open('oldFiles.json','w',encoding='utf8') as f:
    isMove=False
    for key,path in allFiles.items():
        mtime=os.path.getmtime(path) #取得修改時間
        secName=os.path.splitext(key) #取得檔案名稱與副檔名
        fullPath=os.path.join(dirPath,createName,key) #完整路徑
        newPath=os.path.join(dirPath,createName)
        if not os.path.exists(newPath): #如果沒有存放舊檔案的資料夾，就新增一個
            os.mkdir(newPath)
        if secName[0]!=createName and secName[1]!='.lnk' and not key in remain:
            if time.time()-mtime>(days*86400):
                shutil.move(path,fullPath) #移動到舊檔案資料夾
                output.setdefault(fullPath,time.time())
                isMove=True
    if isMove:
        print('檔案整理成功!')
    else:
        print('本次執行無需更動檔案!')
    json.dump(output,f,ensure_ascii=False) #輸出記錄舊檔案及時間的json