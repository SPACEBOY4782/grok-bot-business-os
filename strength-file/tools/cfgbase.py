"""Shared colors and Ken Burns helpers for Desk Dog episode configs.

Set STRENGTH_FILE_MUSIC_DIR to the folder that holds background music files.
Music itself is not included in this repo.
"""
import os
from pathlib import Path

OR=(255,106,19); WH=(255,255,255); YEL=(255,205,40); DK=(18,18,18); CH=(40,30,60)
M=os.environ.get("STRENGTH_FILE_MUSIC_DIR", str(Path(__file__).resolve().parent.parent / "music"))
if not M.endswith("/"):
    M = M + "/"
# fraction of each generated panel's top that is blank (left empty for captions); the camera crops it away
BE={20:{i:0 for i in range(1,7)},18:{i:0 for i in range(1,7)},19:{i:0 for i in range(1,7)},16:{i:0 for i in range(1,7)},17:{i:0 for i in range(1,7)},13:{1:0,2:.26,3:.23,4:0,5:.23,6:0},14:{1:0,2:.29,3:.19,4:0,5:.26,6:.31},15:{1:.30,2:.30,3:.24,4:.21,5:.10,6:.31}}
def kb(ep,p,fx=0.5,dz=0.1,add=0.0,fy=None):
    be=BE[ep][p]; z0=max(1.0,1/(1-be)+0.02)+add
    f=fy if fy is not None else (1.0 if be>0 else 0.5)
    return (z0,z0+dz,(fx,f),(fx,f))
