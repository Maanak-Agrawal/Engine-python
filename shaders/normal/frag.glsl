#version 330
uniform sampler2D tex; 

in vec2 uvs;
out vec4 fColor;

void main() 
{

	vec3 color = vec3(texture(tex, uvs).rgb);
	if (color.rgb == vec3(0.0)) 
	{
		discard; // Discard black pixels
	}

	fColor = vec4(texture(tex, uvs).rgb, 1.0);
}