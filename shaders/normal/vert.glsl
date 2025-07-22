#version 330 core
in vec2 texcoord;
in vec2 vert;
in vec2 instancePosition;
out vec2 uvs;

uniform vec2 screenSize;

void main() {
	uvs = texcoord;

	float x = 2 * (instancePosition.x / screenSize.x) - 1;
	float y = 1 - 2 * (instancePosition.y / screenSize.y);
	gl_Position = vec4(vert + vec2(x, y), 0.0, 1.0);
}