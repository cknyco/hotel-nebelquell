"""Shader graphs written as formulas: `S` wraps a node socket and overloads arithmetic."""
import bpy


def rgb(code):
    """Hex sRGB colour as linear RGB."""
    return tuple(((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
                 for c in (int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)))


class S:
    """A socket inside a graph."""

    def __init__(self, graph, socket):
        self.g, self.socket = graph, socket

    def _math(self, op, other, swap=False):
        vector = self.socket.type != "VALUE" or isinstance(other, tuple) or (isinstance(other, S) and other.socket.type != "VALUE")
        a, b = (other, self) if swap else (self, other)
        return self.g.node("VectorMath" if vector else "Math", 0, {"operation": op}, [a, b])

    def __add__(self, other): return self._math("ADD", other)
    def __radd__(self, other): return self._math("ADD", other)
    def __mul__(self, other): return self._math("MULTIPLY", other)
    def __rmul__(self, other): return self._math("MULTIPLY", other)
    def __sub__(self, other): return self._math("SUBTRACT", other)
    def __rsub__(self, other): return self._math("SUBTRACT", other, True)
    def __pow__(self, other): return self._math("POWER", other)
    def max(self, other): return self._math("MAXIMUM", other)
    def min(self, other): return self._math("MINIMUM", other)
    def abs(self): return self.g.node("Math", 0, {"operation": "ABSOLUTE"}, [self])
    def fract(self): return self.g.node("Math", 0, {"operation": "FRACT"}, [self])

    def step(self, lo, hi, a=0.0, b=1.0):
        """Smoothly from a to b while the value goes from lo to hi."""
        return self.g.node("MapRange", 0, {"interpolation_type": "SMOOTHSTEP"}, [self, lo, hi, a, b])

    def xyz(self):
        return tuple(self.g.node("SeparateXYZ", i, {}, [self]) for i in range(3))


class Graph:
    """One material and shorthand for the nodes the game uses."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nodes, self.links = self.mat.node_tree.nodes, self.mat.node_tree.links
        self.nodes.clear()
        self.out = self.nodes.new("ShaderNodeOutputMaterial")
        self.tex = self.node("Attribute", 1, {"attribute_name": "tex"})
        self.rnd = self.node("Attribute", 2, {"attribute_name": "rnd"})
        self.pos = self.node("NewGeometry", 0)
        self.normal = self.node("NewGeometry", 1)

    def node(self, kind, output=0, props=None, inputs=(), **named):
        """A new node; inputs by position or by name. Values may be sockets, numbers or tuples. Returns one output."""
        node = self.nodes.new("ShaderNode" + kind)
        for key, value in (props or {}).items():
            setattr(node, key, value)
        slots = {s.name.replace(" ", "_"): s for s in reversed(node.inputs)}
        for slot, value in [*zip(node.inputs, inputs), *((slots[k], v) for k, v in named.items())]:
            if isinstance(value, S):
                self.links.new(value.socket, slot)
            elif slot.type == "RGBA":
                slot.default_value = (*value, 1.0)
            elif slot.type == "VECTOR" and not isinstance(value, tuple):
                slot.default_value = (value,) * 3
            else:
                slot.default_value = value
        return S(self, node.outputs[output])

    def noise(self, vector, scale, detail=3.0, rough=0.55, distortion=0.0):
        return self.node("TexNoise", 0, Vector=vector, Scale=scale, Detail=detail, Roughness=rough, Distortion=distortion)

    def wobble(self, vector, scale, amount):
        """The vector pushed about by noise, for irregular cracks and patches."""
        push = self.node("TexNoise", 1, Vector=vector, Scale=scale) - (0.5, 0.5, 0.5)
        return vector + push * (amount, amount, amount)

    def cells(self, vector, scale, feature="F1", output=0):
        return self.node("TexVoronoi", output, {"feature": feature}, Vector=vector, Scale=scale)

    def cracks(self, vector, scale, width=0.02, wobble=0.25):
        """1 on thin irregular lines, 0 elsewhere."""
        return self.cells(self.wobble(vector, scale * 1.5, wobble / scale), scale, "DISTANCE_TO_EDGE").step(0, width, 1, 0)

    def mix(self, a, b, factor):
        node = self.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        for slot, value in ((0, factor), (6, a), (7, b)):
            if isinstance(value, S):
                self.links.new(value.socket, node.inputs[slot])
            else:
                node.inputs[slot].default_value = (*value, 1.0) if slot else value
        return S(self, node.outputs[2])

    def blend(self, a, b, factor):
        """Mix two shaders."""
        return self.node("MixShader", 0, {}, [factor, a, b])

    def occlusion(self, distance=0.25):
        """1 in the open, lower in corners."""
        return self.node("AmbientOcclusion", 1, {"samples": 4}, Distance=distance)

    def edges(self, radius=0.008):
        """1 on sharp outer and inner edges, 0 on flat parts."""
        soft = self.node("Bevel", 0, {"samples": 4}, Radius=radius)
        return self.node("VectorMath", 1, {"operation": "DOT_PRODUCT"}, [soft, self.normal]).step(0.80, 0.985, 1, 0)

    def bump(self, height, distance, normal=None):
        named = {"Normal": normal} if normal else {}
        return self.node("Bump", 0, Height=height, Distance=distance, Strength=1.0, **named)

    def surface(self, shader, volume=False):
        self.links.new(shader.socket, self.out.inputs["Volume" if volume else "Surface"])
