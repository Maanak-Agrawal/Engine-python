#version 330
uniform sampler2D tex; 

in vec2 uvs;
out vec4 fColor;

void main() {
	fColor = vec4(texture(tex, uvs).rgb, 1.0);
}