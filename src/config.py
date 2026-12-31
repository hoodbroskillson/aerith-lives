# Where your own files are. build.py fills these in from the command line.
import os
DISC=os.environ.get('FF7_DISC1','')          # your disc 1 image, 2352 bytes per sector (.bin)
CACHE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cache')   # made on your PC from your disc, never committed
os.makedirs(CACHE,exist_ok=True)
