import moderngl


def make_shade(framebuffer):
    ctx = moderngl.get_context()
    pipeline = ctx.pipeline(
        'shade.vert',
        'shade.frag',
        uniforms={'Color': 'vec4'},
        vertex_array=ctx.empty_vertex_array,
        framebuffer=framebuffer,
        vertices=3,
        blend={
            'src': 'src_alpha',
            'dst': 'one_minus_src_alpha',
            'src_alpha': 'one',
            'dst_alpha': 'zero',
        },
    )
    pipeline['Color'] = (0.0, 0.0, 0.0, 0.0)
    return pipeline
