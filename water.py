import moderngl


def make_water(uniform_buffer, depth_texture, framebuffer):
    ctx = moderngl.get_context()
    sampler = ctx.sampler(
        depth_texture,
        wrap_x='clamp_to_edge',
        wrap_y='clamp_to_edge',
        min_filter='nearest',
        mag_filter='nearest',
    )
    pipeline = ctx.pipeline(
        'water.vert',
        'water.frag',
        samplers={'Depth': 0},
        uniform_buffers={'Common': 0},
        uniforms={
            'Time': 'float',
            'WaterLevel': 'float',
        },
        vertex_array=ctx.empty_vertex_array,
        framebuffer=framebuffer,
        resources=ctx.resources(samplers={0: sampler}, uniform_buffers={0: uniform_buffer}),
        vertices=3,
        blend={
            'src': 'src_alpha',
            'dst': 'one_minus_src_alpha',
            'src_alpha': 'one',
            'dst_alpha': 'zero',
        },
    )
    pipeline['Time'] = 0.0
    pipeline['WaterLevel'] = 0.0
    return pipeline
