"""finer meshes than brep.py makes by default"""
import brep
brep.CHORD = 0.02; brep.ANG = brep.math.radians(10)
