import struct

import moderngl


class Particles:
    def __init__(self, uniform_buffer, model, framebuffer):
        ctx = moderngl.get_context()
        self.instance = struct.Struct('3f 4f 1f 3f')
        self.vertex_buffer = ctx.buffer(open(model, 'rb').read())
        self.instance_buffer = ctx.buffer(size=self.instance.size * 10000)
        self.pipeline = ctx.pipeline(
            'particles.vert',
            'particles.frag',
            uniform_buffers={'Common': 0},
            vertex_array=ctx.vertex_array([
                *self.vertex_buffer.bind('3f 3f 12x', 0, 1),
                *self.instance_buffer.bind('3f 4f 1f 3f /i', 2, 3, 4, 5),
            ]),
            framebuffer=framebuffer,
            resources=ctx.resources(uniform_buffers={0: uniform_buffer}),
            vertices=self.vertex_buffer.size // 36,
            depth_test=True,
            cull_face='back',
        )
        self.instances = []

    def add(self, position, velocity, rotation, scale, color):
        self.instances.append([position, velocity, rotation, scale, color])

    def update(self):
        remove = False
        for position, velocity, rotation, scale, color in self.instances:
            position[0] += velocity[0]
            position[1] += velocity[1]
            position[2] += velocity[2]
            velocity[2] -= 0.01
            if position[2] < -1.0:
                remove = True

        if remove:
            self.instances = [x for x in self.instances if x[0][2] >= -1.0]

    def render(self):
        data = bytearray()
        for position, velocity, rotation, scale, color in self.instances:
            data.extend(self.instance.pack(*position, *rotation, scale, *color))
        self.instance_buffer.write(data)
        self.pipeline.instances = len(self.instances)
        self.pipeline.run()
