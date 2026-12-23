"""Writes the STEP files into ../step : one file for every made part, and an assembly for each group.   python3 make_step.py [drive] [gripper] [fixtures] [camera]   (nothing = all four)
Every file is read back with the separate reader in brep.py and its volume compared."""
import os, sys, time, shutil, tempfile
from model2 import *
import stepwrite, brep as _br
from stepwrite import Step, brep
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'step'); WHAT = sys.argv[1:] or ['drive', 'gripper', 'fixtures', 'camera']; TMP = tempfile.mkdtemp()
AL, ST, SS, DK, PL, BZ_ = (.80,.82,.85), (.55,.57,.60), (.72,.73,.75), (.22,.23,.25), (.75,.82,.86), (.72,.55,.30)
def back(path, want):
    m = _br.StepModel(path); worst = 0; n = 0
    for nm, col, sols in m.parts():
        for s_ in sols:
            S = m.solid(s_); V, N, T = _br.mesh_solid(S); o = _br.check_watertight(V, T); v = _br.volume(V, T); w = want[nm]; assert o == 0, (path, nm, 'open', o); worst = max(worst, abs(v/w-1)); n += 1
    return n, worst
def write(folder, title, asm, MADE, REST):
    """MADE : (file name, solid, color, [places]) ; REST : (name, solid, color)"""
    t0 = time.time(); B = {}; W = {}; shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder+'/machined'); sh = 9
    for nm, s, col, _ in MADE:
        B[nm] = brep(s, nm); W[nm] = s.vol(); f = Step(title+', '+nm); f.head(); f.part(nm, [B[nm]], col); p = '%s/machined/%s.step' % (folder, nm); f.save(p); n, w = back(p, W); sh = min(sh, B[nm].short); lo, hi = s.box(); print('%-34s %3d faces  read back %.4f%% off  %6.1f kB  %s in' % (nm, len(B[nm].F), 100*w, os.path.getsize(p)/1e3, ' x '.join('%.2f' % (v/25.4) for v in sorted(hi-lo, reverse=True))))
    f = Step(title+', assembly'); f.head(); kids = [(nm, f.part(nm, [B[nm]], col)) for nm, s, col, _ in MADE]; left = []
    for nm, s, col in REST:
        try:
            b = brep(s, nm); g = Step(nm); g.head(); g.part(nm, [b], col); g.save(TMP+'/one.step'); back(TMP+'/one.step', {nm: s.vol()})
        except Exception as e: left.append((nm, type(e).__name__, str(e)[-60:])); continue
        W[nm] = s.vol(); kids.append((nm, f.part(nm, [b], col)))
    f.assembly(asm, kids); p = '%s/%s_assembly.step' % (folder, asm); f.save(p); n, w = back(p, W); print('assembly', n, 'solids, worst volume difference %.3f%%' % (100*w), '%.2f MB' % (os.path.getsize(p)/1e6), 'left out', left or 'none', 'shortest edge %.2f' % sh, '%.0f s' % (time.time()-t0))
REF = (.35,.42,.50); BUY = (.6,.62,.65)
if 'drive' in WHAT:
    P, K = make_b(); M = [('B1_housing_6061','body',AL), ('B2_cover_6061','cover',AL), ('B3_hub_17-4','hub',SS), ('B6_clip_holder_6061','holder',AL), ('B7_battery_cover_6061','bdoor',AL), ('S1_moving_jaw_with_sensor_6061','vjawM',AL), ('S2_sensor_pin_17-4','spin',SS), ('S3_sensor_cover_6061','scov',AL), ('S4_fixed_step_jaw_6061','vjawF',AL)]
    u = [k for _, k, _ in M]; write(OUT+'/vise_drive', 'DX6 clamp drive rev B8', 'DX6_clamp_drive_revB8', [(n, P[k], c, None) for n, k, c in M], [(('REF_vise_' if k[0] == 'v' and k != 'vent' else 'buy_')+k, s, REF if k[0] == 'v' and k != 'vent' else BUY) for k, s in P.items() if k not in u and not k.startswith(('vpar','vpart','bf'))])
if 'gripper' in WHAT:
    for go in range(12): # the solid cutter nudges things a hair differently each time, so build again until every part writes
        try: P, K = make_g(); [brep(P[k], k) for k in P if isinstance(P[k], Sol)]; print('build', go+1, 'is good'); break
        except Exception as e: print('build', go+1, type(e).__name__, str(e)[:70])
    M = [('G1_body_6061','gbody',AL), ('G2_gear_cover_6061','gcover',AL), ('G3_clear_cover_polycarbonate','gwin',PL), ('G4_shank_4140','gshank',ST), ('G5_slide_6061_make_2','gAslide',AL), ('G6_finger_7075_make_2','gAfing',AL), ('G7_pad_4140_make_2','gApad',ST), ('G8_nut_block_bronze_make_2','gAnut',BZ_), ('G9_pad_washer_make_2','gAret',ST), ('G10_stop_ring_4140','gstop',ST), ('G11_screw_blank_T8x2_left_and_right','gscr',SS), ('G12_gear_hub_6061','ghub',AL)]
    u = [k for _, k, _ in M]; two = {'gB'+k[2:]: n.replace('_make_2','') for n, k, _ in M if k[:2] == 'gA'}; col = {'gB'+k[2:]: c for n, k, c in M if k[:2] == 'gA'}; write(OUT+'/gripper', 'Radio gripper rev A4', 'Radio_gripper_revA4', [(n, P[k], c, None) for n, k, c in M], [(two.get(k, 'buy_'+k)+('_second' if k in two else ''), s, col.get(k, BUY)) for k, s in P.items() if k not in u and not k.startswith('gbf')])
if 'fixtures' in WHAT:
    import cell as C; fp = C.flip_parts(); tr = C.tray(); fr = C.frame(1); n = np.array
    M = [('C1_stack_cap_make_8', C.cap(), DK), ('C2_tray_pan_6061_make_2', tr['pan'], AL), ('C3_blank_bar_6061_make_16', tr['bar1'], AL), ('C4_tray_rod_make_44', C.rod().moved((C.rods()[0][0], C.rods()[0][1], 0)), ST), ('C5_tray_handle_6061_make_2', tr['handle'], AL), ('C6_front_runner_6061_make_2', fr['run0'], AL), ('C7_back_runner_6061', fr['run1'], AL), ('C8_end_stop_6061_make_2', fr['endstop'], AL), ('C9_latch_pin_make_2', fr['pin'], ST), ('C10_splash_wall_make_2', C.wall(1), SS), ('C11_flip_base_6061', fp['fbase'], AL), ('C12_flip_shoe_acetal', C.shoe().moved(n(C.FLIP)), DK), ('C13_flip_shaft', fp['fshaft'], ST), ('C14_left_front_runner_6061', C.left_front(), AL)]
    R = [('C4_rod_%d' % k, C.rod().moved((C.TX+x, C.TY0+y, 0)), ST) for k, (x, y) in enumerate(C.rods()) if k]+[('C3_bar_%d' % k, tr['bar1'].moved((C.TX+x-C.BARS[0][0], C.TY0+y-C.BARS[0][1], 0)), AL) for k, (x, y) in enumerate(C.BARS) if k]+[('buy_'+k, v, BUY) for k, v in {**fp, **fr}.items() if k[:5] in ('fbolt','fbush','fstop','rbolt','ebolt')]
    at = {'C1_stack_cap_make_8': (C.TX, C.TY0, C.ZB+3*C.BZ), 'C2_tray_pan_6061_make_2': (C.TX, C.TY0, 0), 'C3_blank_bar_6061_make_16': (C.TX, C.TY0, 0), 'C4_tray_rod_make_44': (C.TX, C.TY0, 0), 'C5_tray_handle_6061_make_2': (C.TX, C.TY0, 0)}; R += [('C1_cap_%d' % k, C.cap().moved((C.TX+c*C.PX, C.TY0+r*C.PY, C.ZB+3*C.BZ)), DK) for k, (c, r) in enumerate(((1,0),(0,1),(1,1)))]
    write(OUT+'/trays_and_flip', 'Vise cell fixtures', 'Right_tray_and_flip_station', [(nm, s.moved(at[nm]) if nm in at else s, c, None) for nm, s, c in M], R)
if 'camera' in WHAT:
    for go in range(12):
        try: P, K = make_c(); Q = {k: P[k] for k in K['MADE_C']}; Q['eclid'] = K['flat_'](K['e_camlid']); [brep(Q[k], k) for k in Q]; print('build', go+1, 'is good'); break
        except Exception as e: print('build', go+1, type(e).__name__, str(e)[:70])
    C_ = {'6061': AL, 'print': DK, 'acetal': DK, 'print_or_6061': AL}; M = [(n, k, C_[m]) for k, (n, m) in K['MADE_C'].items()]; two = {'ebarB': 'E7_display_bar_second', 'eclid': 'E5_camera_cover'}
    write(OUT+'/camera_box', 'Camera box rev A', 'Camera_box_revA', [(n, Q[k], c, None) for n, k, c in M if k != 'eclid'], [(two.get(k, ('REF_haas_' if k[0] == 'h' else 'buy_')+k), s, REF if k[0] == 'h' else BUY) for k, s in P.items() if (k not in K['MADE_C'] or k == 'eclid') and k[0] != 'q' and not k.startswith(('hk','hlgrn','hlred'))])
    f = Step('Camera box rev A, E5_camera_cover'); f.head(); f.part('E5_camera_cover', [brep(Q['eclid'], 'E5_camera_cover')], AL); p = OUT+'/camera_box/machined/E5_camera_cover.step'; f.save(p); print('E5_camera_cover, drawn flat, read back %.4f%% off' % (100*back(p, {'E5_camera_cover': Q['eclid'].vol()})[1]))
shutil.rmtree(TMP, ignore_errors=True)
