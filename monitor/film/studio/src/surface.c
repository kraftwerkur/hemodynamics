// Single software surface. All scene composition, timing and data live in Blood.
#include <SDL2/SDL.h>
#include <cairo/cairo.h>
#include <stdio.h>
static SDL_Window *win;
static SDL_Surface *screen;
static cairo_surface_t *frame,*images[16];
static cairo_t *c;
static int w,h;
int hd_open(int width,int height){
 w=width;h=height;
 SDL_setenv("SDL_VIDEODRIVER","x11",1);
 SDL_SetHint(SDL_HINT_FRAMEBUFFER_ACCELERATION,"0");
 if(SDL_Init(SDL_INIT_VIDEO))return 0;
 win=SDL_CreateWindow("Hemodynamics",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,w,h,0);
 if(!win||!(screen=SDL_GetWindowSurface(win)))return 0;
 frame=cairo_image_surface_create(CAIRO_FORMAT_ARGB32,w,h);
 c=cairo_create(frame);return 1;
}
int hd_load(uint64_t i,const unsigned char *name,size_t len){
 if(i>=16||len>=64)return 0;
 char path[64];memcpy(path,name,len);path[len]=0;
 if(images[i])cairo_surface_destroy(images[i]);
 images[i]=cairo_image_surface_create_from_png(path);
 return cairo_surface_status(images[i])==CAIRO_STATUS_SUCCESS;
}
void hd_blit(uint64_t i,float x,float y,float width,float height,float clip,float alpha){
 cairo_surface_t *s=images[i];cairo_save(c);
 cairo_rectangle(c,x,y,width,clip);cairo_clip(c);
 cairo_translate(c,x,y);cairo_scale(c,width/cairo_image_surface_get_width(s),height/cairo_image_surface_get_height(s));
 cairo_set_source_surface(c,s,0,0);cairo_paint_with_alpha(c,alpha);cairo_restore(c);
}
static void ink(unsigned col,float a){
 cairo_set_source_rgba(c,(col>>16)/255.,(col>>8&255)/255.,(col&255)/255.,a);
}
void hd_shape(int mode,float x,float y,float a,float b,float size,unsigned col,float alpha){
 cairo_save(c);ink(col,alpha);
 if(mode==0){cairo_rectangle(c,x,y,a,b);cairo_fill(c);}
 if(mode==1){cairo_set_line_width(c,size);cairo_set_line_cap(c,CAIRO_LINE_CAP_ROUND);cairo_move_to(c,x,y);cairo_line_to(c,a,b);cairo_stroke(c);}
 if(mode>=2){
 cairo_translate(c,x,y);cairo_scale(c,a,b);
 if(mode==4){
 cairo_pattern_t *p=cairo_pattern_create_radial(.12,.05,0,0,0,1);
 cairo_pattern_add_color_stop_rgb(p,0,.21,0,.015);
 cairo_pattern_add_color_stop_rgb(p,.64,.55,.003,.012);
 cairo_pattern_add_color_stop_rgb(p,.84,.89,.03,.014);
 cairo_pattern_add_color_stop_rgb(p,.94,1,.38,.23);
 cairo_pattern_add_color_stop_rgba(p,1,.89,.06,.02,.48);
 cairo_set_source(c,p);cairo_pattern_destroy(p);}
 if(mode==3){
 cairo_pattern_t *p=cairo_pattern_create_radial(0,0,0,0,0,1);
 for(int i=0;i<=5;i++){double k=1-i*.2;cairo_pattern_add_color_stop_rgba(p,i*.2,(col>>16)/255.,(col>>8&255)/255.,(col&255)/255.,alpha*k*k*k);}
 cairo_set_source(c,p);cairo_pattern_destroy(p);}
 cairo_arc(c,0,0,1,0,6.284);cairo_fill(c);}
 cairo_restore(c);
}
float hd_text(const unsigned char *buf,size_t len,float x,float y,float size,float sx,int face,unsigned col,float alpha,float align){
 char *s=SDL_malloc(len+1);memcpy(s,buf,len);s[len]=0;
 cairo_save(c);cairo_translate(c,x,y);cairo_scale(c,sx,1);
 cairo_select_font_face(c,face==1?"Liberation Mono":face==2?"Liberation Sans":"Liberation Serif",0,face==3);
 cairo_set_font_size(c,size);cairo_text_extents_t e;cairo_text_extents(c,s,&e);
 if(alpha>0){ink(col,alpha);cairo_move_to(c,-e.x_advance*align,0);cairo_show_text(c,s);}
 cairo_restore(c);SDL_free(s);return e.x_advance*sx;
}
int hd_present(void){
 cairo_surface_flush(frame);
 if(SDL_ConvertPixels(w,h,SDL_PIXELFORMAT_ARGB8888,cairo_image_surface_get_data(frame),4*w,screen->format->format,screen->pixels,screen->pitch))return 0;
 SDL_PumpEvents();return !SDL_UpdateWindowSurface(win)&&!cairo_status(c);
}
void hd_close(void){
 for(int i=0;i<16;i++)if(images[i])cairo_surface_destroy(images[i]);
 cairo_destroy(c);cairo_surface_destroy(frame);SDL_DestroyWindow(win);SDL_Quit();
}
void hd_clip(float x,float y,float width,float height){
 cairo_reset_clip(c);cairo_rectangle(c,x,y,width,height);cairo_clip(c);
}
int hd_capture(const char *path){return cairo_surface_write_to_png(frame,path)==CAIRO_STATUS_SUCCESS;}
int hd_raw(void){return fwrite(cairo_image_surface_get_data(frame),4,w*h,stdout)==(size_t)w*h;}
void hd_sleep(unsigned ms){SDL_Delay(ms);}
int hd_event(void){
 SDL_Event e;
 while(SDL_PollEvent(&e)){
  if(e.type==SDL_QUIT)return -1;
  if(e.type==SDL_KEYDOWN)return e.key.keysym.sym;
  if(e.type==SDL_MOUSEBUTTONDOWN)return 100000+e.button.y*2000+e.button.x;
  if(e.type==SDL_MOUSEWHEEL)return e.wheel.y>0?SDLK_UP:SDLK_DOWN;
 }
 return 0;
}
