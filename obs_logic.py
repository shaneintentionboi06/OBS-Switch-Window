import obsws_python as obs
import csv
info_file = 'Connectioninfo.csv'
class OBS_Connection:    
    def __init__(self,host,password,port,scene):
        self.Connection = self.OBSConnect(host,password,port)
        self.scene = scene
        self.itemdict = {item['sourceName'] : item['sceneItemId'] for item in self.Connection.get_scene_item_list(scene).scene_items}
    def fetch_info(self):
        try:
            host,password,port = None,None,None
            with open(info_file,'r+') as file:
                Reader = list(csv.reader(file))
                host,password,port = Reader[0][0],Reader[0][1],eval(Reader[0][2])
                return host,password,port
        except FileNotFoundError as err:
            print('Lagta hai naya User hai')
            host,password,port = '192.168.1.190','my password',4455

    def write_info(self,host='192.168.1.190',password='my password',port=4455):
        with open(info_file,'w') as file:
            Writer = csv.writer(file)
            Writer.writerow((host,password,port))
    def OBSConnect(self,host='192.168.1.190',password='my password',port=4455):
        try:
            cl = obs.ReqClient(host=host,port=port,password=password)
            return cl
        except TimeoutError:
            print('Connection Failed')
            host,password,port = input("Enter Host's IP Address"),input("Enter Password "),int(input("Enter Port "))
            self.write_info(host,password,port) 
            self.OBSConnect(host=host,password=password,port=port)
    def make_it_visible(self,name):
        for Name,ID in self.itemdict.items():
            if Name == name: self.Connection.set_scene_item_enabled(self.scene,ID, enabled=True)
            else: self.Connection.set_scene_item_enabled(self.scene,ID, enabled=False)
if __name__ == '__main__':
    try:
        Clt = OBS_Connection(host='localhost',password='lBpCeXP8bgnBJdTC',port=4456,scene="Present (SRS)")
        print(tuple(Clt.itemdict.keys()))
        # for i in list(Clt.Connection.get_scene_item_list('Present (SRS)')):
            # print(i)
        print('Hogaya')
    except Exception as err:
        print("Error: ",err)
        