import bpy
tile = bpy.data.objects["tile-base"]
vs = tile.data.vertices
def count(pred):
    return sum(1 for v in vs if pred(v.co.x*1000, v.co.y*1000, v.co.z*1000))
print("plug corner +x-y:", count(lambda x,y,z: x>17 and y<-17 and z<3))
print("plug corner +x+y:", count(lambda x,y,z: x>17 and y>17 and z<3))
print("plug corner -x-y:", count(lambda x,y,z: x<-17 and y<-17 and z<3))
print("plug corner -x+y:", count(lambda x,y,z: x<-17 and y>17 and z<3))
print("plug total z<3:", count(lambda x,y,z: z<3))
print("slab total 3<z<8:", count(lambda x,y,z: 3<z<8))
