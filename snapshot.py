from pathlib import Path
from types import SimpleNamespace
import numpy as np
import renderer_core as R
SCHEMA=1
def save(rt,path):
    np.savez_compressed(path,schema=np.array(SCHEMA,np.int32),frame=np.array(rt.frame,np.int32),W=rt.W,
        road_origin=rt.road.origin,road_height=np.array(rt.road.height),road_scores=rt.road.scores,
        vertical_origin=rt.vert.origin,vertical_visible=rt.vert.visible,vertical_cls=rt.vert.cls,
        tsdf_origin=rt.volume.origin,sdf=rt.volume.sdf,weight=rt.volume.weight,support=rt.volume.support,
        paint_origin=rt.paint.origin,paint_height=np.array(rt.paint.height),paint_mask=rt.paint_mask,
        actors=np.asarray(rt.actors,dtype=np.float64).reshape(-1,11))
class Snapshot:
    def __init__(self,path):
        with np.load(path,allow_pickle=False) as a:
            assert int(a['schema'])==SCHEMA
            self.d={k:a[k] for k in a.files}
        d=self.d
        for k,shape,dtype in [('W',(4,4,4),np.float32),('road_scores',(3,384,384),np.float32),('vertical_visible',(256,24,256),np.int8),('vertical_cls',(256,24,256),np.uint8),('sdf',(256,24,256),np.float32),('weight',(256,24,256),np.float32),('support',(256,24,256),np.uint8),('paint_mask',(960,960),np.bool_)]:
            assert d[k].shape==shape and d[k].dtype==dtype,(k,d[k].shape,d[k].dtype)
        assert d['actors'].ndim==2 and d['actors'].shape[1]==11
        self.road=SimpleNamespace(origin=d['road_origin'],height=float(d['road_height']),scores=d['road_scores'])
        self.paint=SimpleNamespace(origin=d['paint_origin'],height=float(d['paint_height']))
    def render(self,B):
        d=self.d;ray=R.rays(256,68)
        static=R.merge(R.merge(R.ground_draw(self.road,B,ray),R.voxel_render(d['vertical_visible'],d['vertical_cls'],d['vertical_origin'],B,ray)),R.raycast(d['tsdf_origin'],d['sdf'],d['weight'],d['support'],B,ray,2))
        bg=R.draw(static,np.linalg.inv(B).astype(np.float32),d['W'],d['actors'].tolist())
        im,mask=R.paint_draw(self.paint,d['paint_mask'],bg,B,ray)
        return static,bg,(im,bg[1],bg[2]),mask
    def orbit(self,azimuth=0,elevation=35,distance=20):
        assert 5<=elevation<=85 and 6<=distance<=50
        W=self.d['W'][0];center=W[:3,3].astype(float);center[1]-=1.65
        back=W[:3,2].astype(float);back[1]=0;back/=np.linalg.norm(back)
        right=np.array([back[2],0,-back[0]])
        a,e=np.deg2rad([azimuth,elevation]);pos=center+distance*(np.cos(e)*(np.cos(a)*back+np.sin(a)*right)+np.array([0,np.sin(e),0]))
        z=pos-center;z/=np.linalg.norm(z);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x)
        B=np.eye(4,dtype=np.float32);B[:3,:3]=np.stack([x,y,z],1);B[:3,3]=pos
        return B
if __name__=='__main__':
    import argparse,time
    from PIL import Image
    p=argparse.ArgumentParser();p.add_argument('snapshot',type=Path);p.add_argument('--azimuth',type=float,default=0);p.add_argument('--elevation',type=float,default=35);p.add_argument('--distance',type=float,default=20);p.add_argument('--out',type=Path,default=Path('view.png'));a=p.parse_args()
    s=Snapshot(a.snapshot);t=time.perf_counter();im=s.render(s.orbit(a.azimuth,a.elevation,a.distance))[2][0];Image.fromarray(im).save(a.out)
    print('CPU render seconds',time.perf_counter()-t)
