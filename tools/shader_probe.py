"""WebGL float readback shared by the CPU painter checks."""

# Render two adjacent rows so derivatives in both axes come from real quads.
SETUP = """source => {
 const canvas=document.createElement('canvas'), g=canvas.getContext('webgl2');
 if(!g.getExtension('EXT_color_buffer_float')) throw Error('float render targets required');
 const p=g.createProgram();
 for(const [type,text] of [[g.VERTEX_SHADER,'void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}'],[g.FRAGMENT_SHADER,source]]){
   const s=g.createShader(type);
   g.shaderSource(s,'#version 300 es\\n'+text);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(s));
   g.attachShader(p,s);
 }
 g.linkProgram(p);
 if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
 g.useProgram(p);
 g.bindFramebuffer(g.FRAMEBUFFER,g.createFramebuffer());
 const buffers=[g.COLOR_ATTACHMENT0,g.COLOR_ATTACHMENT1,g.COLOR_ATTACHMENT2];
 for(const buf of buffers){
   const tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,tex);
   g.texStorage2D(g.TEXTURE_2D,1,g.RGBA32F,7680,2);
   g.framebufferTexture2D(g.FRAMEBUFFER,buf,g.TEXTURE_2D,tex,0);
 }
 g.drawBuffers(buffers);
 window.probe=([w,h,t,m,row,offset=0])=>{
   g.viewport(0,0,w,2);
   for(const [key,value] of Object.entries({w,h,t,m,row,offset}))g.uniform1f(g.getUniformLocation(p,key),value);
   g.drawArrays(g.TRIANGLES,0,3);
   const a=new Float32Array(w*4);
   return buffers.map(buf=>{
     g.readBuffer(buf);g.readPixels(0,0,w,1,g.RGBA,g.FLOAT,a);
     if(g.getError())throw Error('probe readback');
     let str='';for(const b of new Uint8Array(a.buffer))str+=String.fromCharCode(b);
     return btoa(str);
   })
 };
}"""
