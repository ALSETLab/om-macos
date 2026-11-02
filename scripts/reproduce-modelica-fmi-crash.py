# Diagnostic: EXPECTED SEGFAULT; run only as a separate process.
import ctypes,json,xml.etree.ElementTree as E
from pathlib import Path
root=Path.home()/'Developer/om-macos-build/fmi-repair-20261101-01'
lib=ctypes.CDLL(str(root/'modelica-fmi-v0.0.11/FMI/Resources/Library/darwin64/libModelicaFMI.dylib'))
P=ctypes.c_void_p;S=ctypes.c_char_p;I=ctypes.c_int;D=ctypes.c_double
lib.FMU_Create.argtypes=[];lib.FMU_Create.restype=P
lib.FMU_Load.argtypes=[P,S,I,S,S,I,S,I,I,I,I,S,I];lib.FMU_Load.restype=None
lib.FMU_FMI2SetupExperiment.argtypes=[P,I,D,D,I,D];lib.FMU_FMI2SetupExperiment.restype=None
lib.FMU_getErrorMessage.argtypes=[P];lib.FMU_getErrorMessage.restype=S
p=root/'modelica-fmi-import/Resources/FMUs/26efb93';xml=E.parse(p/'modelDescription.xml').getroot()
x=lib.FMU_Create();print('created',x,flush=True)
lib.FMU_Load(x,str(p).encode(),2,b'DecayCS',b'ctypes-test',1,xml.attrib['guid'].encode(),0,0,0,0,b'ctypes.log',0)
print('loaded',lib.FMU_getErrorMessage(x),flush=True)
lib.FMU_FMI2SetupExperiment(x,1,1e-8,0.,1,1.)
print('setup',lib.FMU_getErrorMessage(x),flush=True)
