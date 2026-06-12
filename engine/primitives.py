"""
Apex Game Engine - Primitive Mesh Data & Shaders

Provides vertex data generators for cube, sphere, and grid primitives,
plus GLSL 330 core shader sources for mesh and grid rendering.
"""
from __future__ import annotations

import math
import numpy as np


# ===================================================================
# Cube Vertices  —  36 vertices (12 triangles), format: (x,y,z, nx,ny,nz)
# ===================================================================

def get_cube_vertices() -> np.ndarray:
    """Return a unit cube centred at the origin as 36 vertices (pos + normal)."""
    # fmt: off
    data = np.array([
        # Front face (z = +0.5, normal 0,0,1)
        -0.5, -0.5,  0.5,  0.0,  0.0,  1.0,
         0.5, -0.5,  0.5,  0.0,  0.0,  1.0,
         0.5,  0.5,  0.5,  0.0,  0.0,  1.0,
         0.5,  0.5,  0.5,  0.0,  0.0,  1.0,
        -0.5,  0.5,  0.5,  0.0,  0.0,  1.0,
        -0.5, -0.5,  0.5,  0.0,  0.0,  1.0,

        # Back face (z = -0.5, normal 0,0,-1)
         0.5, -0.5, -0.5,  0.0,  0.0, -1.0,
        -0.5, -0.5, -0.5,  0.0,  0.0, -1.0,
        -0.5,  0.5, -0.5,  0.0,  0.0, -1.0,
        -0.5,  0.5, -0.5,  0.0,  0.0, -1.0,
         0.5,  0.5, -0.5,  0.0,  0.0, -1.0,
         0.5, -0.5, -0.5,  0.0,  0.0, -1.0,

        # Left face (x = -0.5, normal -1,0,0)
        -0.5, -0.5, -0.5, -1.0,  0.0,  0.0,
        -0.5, -0.5,  0.5, -1.0,  0.0,  0.0,
        -0.5,  0.5,  0.5, -1.0,  0.0,  0.0,
        -0.5,  0.5,  0.5, -1.0,  0.0,  0.0,
        -0.5,  0.5, -0.5, -1.0,  0.0,  0.0,
        -0.5, -0.5, -0.5, -1.0,  0.0,  0.0,

        # Right face (x = +0.5, normal 1,0,0)
         0.5, -0.5,  0.5,  1.0,  0.0,  0.0,
         0.5, -0.5, -0.5,  1.0,  0.0,  0.0,
         0.5,  0.5, -0.5,  1.0,  0.0,  0.0,
         0.5,  0.5, -0.5,  1.0,  0.0,  0.0,
         0.5,  0.5,  0.5,  1.0,  0.0,  0.0,
         0.5, -0.5,  0.5,  1.0,  0.0,  0.0,

        # Top face (y = +0.5, normal 0,1,0)
        -0.5,  0.5,  0.5,  0.0,  1.0,  0.0,
         0.5,  0.5,  0.5,  0.0,  1.0,  0.0,
         0.5,  0.5, -0.5,  0.0,  1.0,  0.0,
         0.5,  0.5, -0.5,  0.0,  1.0,  0.0,
        -0.5,  0.5, -0.5,  0.0,  1.0,  0.0,
        -0.5,  0.5,  0.5,  0.0,  1.0,  0.0,

        # Bottom face (y = -0.5, normal 0,-1,0)
        -0.5, -0.5, -0.5,  0.0, -1.0,  0.0,
         0.5, -0.5, -0.5,  0.0, -1.0,  0.0,
         0.5, -0.5,  0.5,  0.0, -1.0,  0.0,
         0.5, -0.5,  0.5,  0.0, -1.0,  0.0,
        -0.5, -0.5,  0.5,  0.0, -1.0,  0.0,
        -0.5, -0.5, -0.5,  0.0, -1.0,  0.0,
    ], dtype=np.float32).reshape(-1, 6)
    # fmt: on
    return data


# ===================================================================
# Sphere Vertices  —  UV sphere, format: (x,y,z, nx,ny,nz)
# ===================================================================

def get_sphere_vertices(sectors: int = 24, stacks: int = 16) -> np.ndarray:
    """Generate a unit UV sphere centred at the origin.

    Returns an array of shape (N, 6) with columns (x, y, z, nx, ny, nz).
    The sphere is built as triangle strips converted to individual triangles.
    """
    vertices: list[list[float]] = []  # (x,y,z, nx,ny,nz) per grid point
    indices: list[int] = []

    # Generate grid points
    for i in range(stacks + 1):
        stack_angle = math.pi / 2.0 - i * math.pi / stacks  # from +π/2 to -π/2
        xy = math.cos(stack_angle)
        z = math.sin(stack_angle)

        for j in range(sectors + 1):
            sector_angle = j * 2.0 * math.pi / sectors

            x = xy * math.cos(sector_angle)
            y = xy * math.sin(sector_angle)
            # position == normal for a unit sphere
            vertices.append([x, z, y, x, z, y])

    # Generate triangle indices
    for i in range(stacks):
        for j in range(sectors):
            k1 = i * (sectors + 1) + j
            k2 = k1 + (sectors + 1)

            if i != 0:
                indices.extend([k1, k2, k1 + 1])
            if i != stacks - 1:
                indices.extend([k1 + 1, k2, k2 + 1])

    verts_array = np.array(vertices, dtype=np.float32)
    tri_verts = verts_array[indices]
    return tri_verts


# ===================================================================
# Grid Vertices  —  XZ-plane lines, format: (x, y, z)
# ===================================================================

def get_grid_vertices(size: int = 20, divisions: int = 20) -> np.ndarray:
    """Generate grid lines on the XZ plane. Returns shape (N, 3)."""
    half = size / 2.0
    step = size / divisions
    lines: list[list[float]] = []

    for i in range(divisions + 1):
        offset = -half + i * step
        # Line parallel to Z axis
        lines.append([offset, 0.0, -half])
        lines.append([offset, 0.0, half])
        # Line parallel to X axis
        lines.append([-half, 0.0, offset])
        lines.append([half, 0.0, offset])

    return np.array(lines, dtype=np.float32)


# ===================================================================
# GLSL Shaders — Mesh (diffuse + ambient)
# ===================================================================

MESH_VERTEX_SHADER: str = """
#version 330 core

layout(location = 0) in vec3 in_position;
layout(location = 1) in vec3 in_normal;

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;

out vec3 fragNormal;
out vec3 fragPos;

void main() {
    vec4 worldPos = model * vec4(in_position, 1.0);
    fragPos = worldPos.xyz;
    fragNormal = mat3(transpose(inverse(model))) * in_normal;
    gl_Position = projection * view * worldPos;
}
"""

MESH_FRAGMENT_SHADER: str = """
#version 330 core

in vec3 fragNormal;
in vec3 fragPos;

uniform vec3 objectColor;
uniform vec3 lightDir;
uniform vec3 lightColor;
uniform vec3 ambientColor;

out vec4 fragColor;

void main() {
    vec3 norm = normalize(fragNormal);
    vec3 ld = normalize(lightDir);

    float diff = max(dot(norm, ld), 0.0);
    vec3 diffuse = diff * lightColor;

    vec3 result = (ambientColor + diffuse) * objectColor;
    fragColor = vec4(result, 1.0);
}
"""


# ===================================================================
# GLSL Shaders — Grid (distance-based fade)
# ===================================================================

GRID_VERTEX_SHADER: str = """
#version 330 core

layout(location = 0) in vec3 in_position;

uniform mat4 view;
uniform mat4 projection;

out float distFromOrigin;

void main() {
    gl_Position = projection * view * vec4(in_position, 1.0);
    distFromOrigin = length(in_position.xz);
}
"""

GRID_FRAGMENT_SHADER: str = """
#version 330 core

in float distFromOrigin;

out vec4 fragColor;

void main() {
    float fade = 1.0 - smoothstep(5.0, 20.0, distFromOrigin);
    vec3 gridGray = vec3(0.35);
    fragColor = vec4(gridGray, fade);
}
"""
