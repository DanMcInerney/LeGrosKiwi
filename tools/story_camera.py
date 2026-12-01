"""Orthographic OpenGL studio for the engineering film. Requires a desktop GL context."""
import ctypes
from dataclasses import dataclass

import glfw
import numpy as np
from OpenGL import GL as gl
from OpenGL.GL import shaders
from PIL import Image, ImageFilter


def unit(value):
    vector = np.asarray(value, dtype=np.float32)
    return vector / np.linalg.norm(vector)


@dataclass
class Camera:
    target: tuple
    eye: tuple
    width: float

    def basis(self):
        toward_eye = unit(self.eye)
        right = unit(np.cross((0, 0, 1), toward_eye))
        return np.stack((right, np.cross(toward_eye, right), toward_eye))

    def project(self, point, w, h):
        right, up, _ = self.basis() @ (np.array(point) - self.target)
        return (w / 2 + right * w / self.width, h / 2 - up * w / self.width)


VERT = '''
#version 120
attribute vec3 position;
attribute vec3 normal;
uniform mat3 camera, light_camera;
uniform mat4 model;
uniform vec3 scale, target, light_scale;
varying vec3 surface, object_position, object_normal, shadow_position;
void main() {
    vec3 world = (model * vec4(position, 1.0)).xyz;
    vec3 world_normal = mat3(model) * normal;
    vec3 view = camera * (world - target);
    gl_Position = vec4(scale * view, 1.0);
    surface = camera * world_normal;
    object_normal = normal;
    object_position = position;
    shadow_position = .5 + .5 * light_scale * (light_camera * (world - target));
}
'''
FRAG = '''
#version 120
uniform vec3 pigment;
uniform sampler2D shadow_map;
uniform int wood;
varying vec3 surface, object_position, object_normal, shadow_position;
void main() {
    vec3 n = normalize(surface);
    if (n.z < 0.) n = -n;
    vec3 key = normalize(vec3(-.65, .8, .65));
    vec3 fill = normalize(vec3(.8, .3, -.3));
    float sky = .61 + .23 * n.y + .35 * max(dot(n,key),0.) + .13 * max(dot(n,fill),0.);
    float spec = pow(max(dot(n,normalize(key+vec3(0.,0.,1.))),0.),28.);
    float visibility = 0.;
    for (int i=-1; i<=1; i++) {
        for (int j=-1; j<=1; j++) {
            float z = texture2D(shadow_map,shadow_position.xy + vec2(i,j)/1024.).r;
            visibility += step(shadow_position.z-.00028,z)/9.;
        }
    }
    vec3 finish = pigment;
    if (wood > 0) {
        vec3 p = object_position;
        float edge = 1. - abs(normalize(object_normal).z);
        float grain = sin(p.y*.34 + 1.8*sin(p.x*.015) + sin(p.y*.09)) + .3*sin(p.y*1.4+p.x*.045);
        finish *= 1. + .029*grain;
        if (wood == 1) finish *= 1. - .14 * edge * (.5+.5*cos(p.z*2.75));
    }
    vec3 rgb = finish * sky * (.77 + .23*visibility) + vec3(.065 * spec);
    gl_FragColor = vec4(rgb,1.0);
}
'''


class Studio:
    def __init__(self, rows, meshes, size):
        self.size = size
        if not glfw.init():
            raise RuntimeError('A desktop OpenGL context is required.')
        glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
        glfw.window_hint(glfw.SAMPLES, 4)
        self.window = glfw.create_window(*size, 'CAD film', None, None)
        if not self.window:
            raise RuntimeError('GLFW could not create an offscreen window.')
        glfw.make_context_current(self.window)
        self.program = shaders.compileProgram(shaders.compileShader(VERT, gl.GL_VERTEX_SHADER),
                                              shaders.compileShader(FRAG, gl.GL_FRAGMENT_SHADER))
        gl.glUseProgram(self.program)
        self.uniforms = {n: gl.glGetUniformLocation(self.program, n) for n in ('camera','light_camera','light_scale','scale','target','model','pigment','wood','shadow_map')}
        self.pos = gl.glGetAttribLocation(self.program, 'position')
        self.normal = gl.glGetAttribLocation(self.program, 'normal')
        gl.glEnableVertexAttribArray(self.pos)
        gl.glEnableVertexAttribArray(self.normal)
        vertices = []
        count = 0
        for row in rows:
            mesh = meshes[row['key']]
            normals = np.cross(mesh[:, 1] - mesh[:, 0], mesh[:, 2] - mesh[:, 0])
            lengths = np.linalg.norm(normals, axis=1, keepdims=True)
            normals /= np.maximum(lengths, 1.e-9)
            buf = np.empty((len(mesh), 3, 6), np.float32)
            buf[:, :, :3] = mesh
            buf[:, :, 3:] = normals[:, None, :]
            vertices.append(buf.reshape(-1, 6))
            row['first'], row['count'] = count, len(mesh) * 3
            row['rgb'] = tuple(int(row['color'][i:i+2], 16) / 255 for i in (1, 3, 5))
            name = row['name']
            row['wood'] = 1 if name in ('deck', 'dock_baseboard') else int(name.startswith(('funnel_block','pack_runner','battery_block')))*2
            count += row['count']
        data = np.concatenate(vertices)
        vbo = gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, vbo)
        gl.glBufferData(gl.GL_ARRAY_BUFFER, data.nbytes, data, gl.GL_STATIC_DRAW)
        gl.glVertexAttribPointer(self.pos, 3, gl.GL_FLOAT, False, 24, ctypes.c_void_p(0))
        gl.glVertexAttribPointer(self.normal, 3, gl.GL_FLOAT, False, 24, ctypes.c_void_p(12))
        gl.glViewport(0, 0, *size)
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glEnable(gl.GL_MULTISAMPLE)
        gl.glClearColor(1., 1., 1., 0.)
        gl.glPixelStorei(gl.GL_PACK_ALIGNMENT, 1)
        self.shadow = gl.glGenTextures(1)
        gl.glBindTexture(gl.GL_TEXTURE_2D,self.shadow)
        gl.glTexImage2D(gl.GL_TEXTURE_2D,0,gl.GL_DEPTH_COMPONENT24,1024,1024,0,gl.GL_DEPTH_COMPONENT,gl.GL_FLOAT,None)
        for field in (gl.GL_TEXTURE_MIN_FILTER,gl.GL_TEXTURE_MAG_FILTER):
            gl.glTexParameteri(gl.GL_TEXTURE_2D,field,gl.GL_NEAREST)
        for field in (gl.GL_TEXTURE_WRAP_S,gl.GL_TEXTURE_WRAP_T):
            gl.glTexParameteri(gl.GL_TEXTURE_2D,field,gl.GL_CLAMP_TO_EDGE)
        self.depth_buffer = gl.glGenFramebuffers(1)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,self.depth_buffer)
        gl.glFramebufferTexture2D(gl.GL_FRAMEBUFFER,gl.GL_DEPTH_ATTACHMENT,gl.GL_TEXTURE_2D,self.shadow,0)
        gl.glDrawBuffer(gl.GL_NONE)
        gl.glReadBuffer(gl.GL_NONE)
        if gl.glCheckFramebufferStatus(gl.GL_FRAMEBUFFER) != gl.GL_FRAMEBUFFER_COMPLETE:
            raise RuntimeError('Could not allocate the studio shadow map.')
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,0)
        self.rows = rows

    def render(self, camera, select, transform, tint):
        """Each batch takes either a translation in mm or a rigid world-to-world 4×4 matrix."""
        w, h = self.size
        u = self.uniforms
        basis = camera.basis()
        light = Camera(camera.target,basis.T @ unit((-.65,.8,.65)),camera.width*1.75)
        light_basis = light.basis()
        light_scale = (2/light.width,2/light.width,-1/3600)
        draw_list = []
        for row in self.rows:
            if select(row):
                model = np.asarray(transform(row), dtype=np.float32)
                if model.shape == (3,):
                    shift = model
                    model = np.eye(4, dtype=np.float32)
                    model[:3, 3] = shift
                draw_list.append((row, model))
        gl.glUniformMatrix3fv(u['light_camera'],1,True,light_basis)
        gl.glUniform3f(u['light_scale'],*light_scale)
        gl.glUniform3f(u['target'], *camera.target)
        gl.glBindTexture(gl.GL_TEXTURE_2D,0)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,self.depth_buffer)
        gl.glViewport(0,0,1024,1024)
        gl.glClear(gl.GL_DEPTH_BUFFER_BIT)
        gl.glUniformMatrix3fv(u['camera'],1,True,light_basis)
        gl.glUniform3f(u['scale'],*light_scale)
        gl.glEnable(gl.GL_POLYGON_OFFSET_FILL)
        gl.glPolygonOffset(1.,1.)
        for row, model in draw_list:
            gl.glUniformMatrix4fv(u['model'], 1, True, model)
            gl.glDrawArrays(gl.GL_TRIANGLES,row['first'],row['count'])
        gl.glDisable(gl.GL_POLYGON_OFFSET_FILL)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,0)
        gl.glViewport(0,0,w,h)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        gl.glBindTexture(gl.GL_TEXTURE_2D,self.shadow)
        gl.glUniform1i(u['shadow_map'],0)
        gl.glUniformMatrix3fv(u['camera'], 1, True, basis)
        gl.glUniform3f(u['scale'], 2 / camera.width, 2 * w / h / camera.width, -1 / 3600)
        for row, model in draw_list:
            gl.glUniformMatrix4fv(u['model'], 1, True, model)
            gl.glUniform3f(u['pigment'], *tint(row))
            gl.glUniform1i(u['wood'],row['wood'])
            gl.glDrawArrays(gl.GL_TRIANGLES, row['first'], row['count'])
        rgba = gl.glReadPixels(0, 0, w, h, gl.GL_RGBA, gl.GL_UNSIGNED_BYTE)
        return Image.frombytes('RGBA', (w, h), rgba).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    def close(self):
        glfw.destroy_window(self.window)
        glfw.terminate()


def on_paper(rendered, paper):
    # The studio matte casts a soft offset shadow. The geometry and occlusions
    # themselves come from the depth-tested viewport.
    alpha = rendered.getchannel('A')
    shadow = alpha.filter(ImageFilter.GaussianBlur(5)).point(lambda a: int(a * .13))
    plate = Image.new('RGB', rendered.size, paper)
    plate.paste((60, 55, 50), (3, 7, rendered.width + 3, rendered.height + 7), shadow)
    plate.paste(rendered, mask=alpha)
    return plate
