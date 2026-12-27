"""All key dimensions of the v2 printer (mm). X left/right, Y front(-)/rear(+), Z up. Change a number here and rebuild."""
W, D, T = 380.0, 400.0, 480.0        # frame outer width, depth, height
E = 20.0                             # 2020 extrusion
XI, YF, YR = W/2-E, -(D/2-E), D/2-E  # inner faces of the frame
S = 3.0                              # aluminium sheet thickness used for every flat plate
RAIL = 300.0                         # all six rails are the same: MGN12H, 300 mm
# --- XY motion ---
PX = PY = 220.0                      # print area
YB_MIN, YB_MAX = -104.0, 116.0       # X-beam centre at front / rear end of the print area
OVER = 1.5                           # extra travel to reach the endstops
NOZ_DY = -40.0                       # nozzle is this far in front of the X-beam centre
NOZ_Z = T-40.0                       # nozzle tip height
BEAM_Z0 = T+2.0                      # underside of the X beam
RAILX_Z = BEAM_Z0+10                 # X rail centre line
XID = 148.0                          # |x| of motor shafts, corner idlers and toothed gantry idlers
YCI = -168.5                         # y of the front corner idlers
YMOT = 150.0                         # y of the XY motor shafts (nominal; slots allow -3/+6)
R_T, R_S, PL = 6.37, 6.5, 0.38       # toothed pitch radius, smooth idler radius (F695), pitch line to belt back
XSM = XID-R_T-(R_S+PL)               # |x| of the smooth gantry idlers
DY_T = -(R_T+R_S+PL)                 # toothed gantry idler y relative to beam centre
Z_LOW, Z_HIGH = T-15.25, T-6.0       # belt centre heights
EXT_DX = -5.0                        # motor shaft sits beside the filament line; MEASURE your extruder (plate slots allow -5..+5)
# --- Z motion ---
BED = 235.0
BYC = (YB_MIN+YB_MAX)/2+NOZ_DY       # bed centre y = middle of the nozzle travel
HB_T = 3.0                           # heated plate: bought part, 235 x 235 x 3 mm, 24 V
HB_HOLE = 170.0                      # spacing of its four 4 mm fixing holes, 32.5 mm from the edges: from the dimension picture on the shop's page
HB_GAP = 17.0                        # heated plate to carrier plate: an 18 mm silicone column pressed by 1 mm
BRD_W, BRD_D = 147.0, 95.0          # control board BTT SKR Pro V1.2: from the maker's dimension drawing
BRD_HX, BRD_HY = 138.0, 86.5         # spacing of its four mounting holes; they are 4.5 mm from the left, right and rear edges and 4.0 mm from the front edge
BRD_SP = 10.0                        # plastic spacer between the deck plate and the board
BRD_Y = -33.0                        # front edge of the board: 20 mm behind the power supply, rear holes clear of the rear deck bar
BRD_X = -39.0                        # left edge of the board: it sits to the right, the bed power module to its left
MOD_W, MOD_L, MOD_H = 45.0, 70.0, 29.0   # bed power module (MOSFET, 25 A): size from the shop's listing
MOD_HX, MOD_HY = 37.8, 62.8          # spacing of its four fixing holes: from the shop's listing; taken to be centred on the module
MOD_X, MOD_Y = -80.5, 24.0           # centre of the module on the deck: rear holes clear of the rear deck bar
JR = 108.0                           # distance of the bed support joints from bed centre
JOINTS = {'left':(-JR,BYC-54), 'right':(JR,BYC-54), 'rear':(0.0,BYC+JR)}
SCREW = {'left':(-138.0,BYC-54), 'right':(138.0,BYC-54), 'rear':(0.0,YR-32)}
Z_MAX = 250.0
