import moderngl


def make_mesh(uniform_buffer, model, framebuffer, blending=False):
    ctx = moderngl.get_context()
    vertex_buffer = ctx.buffer(open(model, 'rb').read())
    blend = None
    if blending:
        blend = {
            'src': 'src_alpha',
            'dst': 'one_minus_src_alpha',
            'src_alpha': 'one',
            'dst_alpha': 'zero',
        }
    pipeline = ctx.pipeline(
        'mesh.vert',
        'mesh.frag',
        uniform_buffers={'Common': 0},
        uniforms={
            'Position': 'vec3',
            'Rotation': 'vec4',
            'Alpha': 'float',
        },
        vertex_array=ctx.vertex_array(vertex_buffer.bind('3f 3f 3f', 0, 1, 2)),
        framebuffer=framebuffer,
        resources=ctx.resources(uniform_buffers={0: uniform_buffer}),
        vertices=vertex_buffer.size // 36,
        depth_test=True,
        cull_face='back',
        blend=blend,
    )
    pipeline['Position'] = (0.0, 0.0, 0.0)
    pipeline['Rotation'] = (0.0, 0.0, 0.0, 0.0)
    pipeline['Alpha'] = 1.0
    return pipeline
