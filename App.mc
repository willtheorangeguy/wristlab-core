import Toybox.Application;
import Toybox.WatchUi;
import Toybox.Graphics;
import Toybox.Communications;
import Toybox.Time;
import Toybox.Background;
import Toybox.System;

(:background, :glance)
class LabApp extends AppBase {
 function initialize(){AppBase.initialize();}
 function getInitialView(){var v=new Dashboard();return [v,new Controls(v)];}
 function getGlanceView(){return [new Summary()];}
 function getServiceDelegate(){return [new Sync()];}
 function onSettingsChanged(){
   Storage.clearValues();
   schedule();
   WatchUi.requestUpdate();
 }
 function schedule(){
   var m=Properties.getValue("minutes");
   if(m>=5){Background.registerForTemporalEvent(new Time.Duration(m*60));}
   else {Background.deleteTemporalEvent();}
 }
 function onBackgroundData(data){if(data!=null){Storage.setValue("data",data); WatchUi.requestUpdate();}}
}
(:background, :glance)
function fetch(path,cb){
 var url=Properties.getValue("baseUrl");
 var token=Properties.getValue("token");
 if(url.find("https://")!=0 || token.equals("")){return false;}
 Communications.makeWebRequest(url+(path.find("tasks/")==0?"/v2/":"/v2/SLUG/")+path,null,{
 :headers=>{"Authorization"=>"Bearer "+token},
 :responseType=>Communications.HTTP_RESPONSE_CONTENT_TYPE_JSON},cb);
 return true;
}
(:background, :glance)
class Sync extends System.ServiceDelegate {
 function initialize(){ServiceDelegate.initialize();}
 function onTemporalEvent(){if(!fetch("summary?browse_mode=1",method(:done))){Background.exit(null);}}
 function done(code,d){Background.exit(code==200 && d instanceof Toybox.Lang.Dictionary && d["title"]!=null ? d : null);}
}
(:glance) class Summary extends WatchUi.GlanceView {
 function initialize(){GlanceView.initialize();}
 function onUpdate(dc){
 var d=Storage.getValue("data");
 dc.setColor(0xCOLOR,Graphics.COLOR_BLACK);dc.clear();
 var h=dc.getHeight();
 var f=Graphics.FONT_XTINY;
 var txt=d==null?"Open to sync":d["title"];
 if(d!=null && dc.getTextWidthInPixels(txt+"  "+age(d),f)<dc.getWidth()-16){txt+="  "+age(d);}
 var flags=Graphics.TEXT_JUSTIFY_LEFT|Graphics.TEXT_JUSTIFY_VCENTER;
 dc.drawText(10,h*37/100,f,"LABEL",flags);
 dc.setColor(0xffffff,Graphics.COLOR_BLACK);
 while(txt.length()>0 && dc.getTextWidthInPixels(txt,f)>dc.getWidth()-14){txt=txt.substring(0,txt.length()-1);}
 dc.drawText(10,h*68/100,f,txt,flags);
 }
}
(:glance) function age(d){
 var n=(Time.now().value()-d["time"])/60;
 return (n>20?"Stale ":"")+n+"m";
}
class Dashboard extends WatchUi.View {
 var pos=0, detail=false, msg="", busy=false;
 var stack=[], focus="", chart=null, diag=false,lastCode=0;
 var data=null, group="", heading="", nextGroup="", nextHeading="", reverse=false;
 function initialize(){
 View.initialize();Application.getApp().schedule();
 data=Storage.getValue("data");refresh();
 }
 function refresh(){
 if(!busy && data!=null && data["rows"].size()>pos){focus=data["rows"][pos]["id"];if(focus==null){focus="";}}
 page(data==null?0:data["offset"],group,heading,false);}
 function page(offset,g,label,backward){
 if(busy){return;}
 nextGroup=g;nextHeading=label;reverse=backward;
 var path="summary?offset="+offset+"&group="+g+"&focus="+focus;
 if(Properties.getValue("hide")){path+="&hide=1";}
 if(Properties.getValue("online")){path+="&online=1";}
 var sort=Storage.getValue("sort");
 if(sort!=null){path+="&sort="+sort;}
 if(g.equals("pins")){
 var pins=Storage.getValue("pins");path+="&pins=";
 if(pins!=null){for(var i=0;i<pins.size();i++){path+=pins[i]+",";}}
 }
 busy=fetch(path,method(:done));
 msg=busy?"Syncing":"Set URL and token";
 WatchUi.requestUpdate();
 }
 function done(code,d){
 busy=false;lastCode=code;
 if(code==200 && d instanceof Toybox.Lang.Dictionary && d["rows"] instanceof Toybox.Lang.Array && d["time"]!=null && d["title"]!=null){
 if(!nextGroup.equals(group)){stack.add([data,pos,group,heading]);}
 group=nextGroup;heading=nextHeading;
 if(group.equals("") && d["offset"]==0){Storage.setValue("data",d);}
 data=d;pos=reverse && d["rows"].size()>0?d["rows"].size()-1:0;
 if(!focus.equals("")){
 for(var i=0;i<d["rows"].size();i++){if(focus.equals(d["rows"][i]["id"])){pos=i;}}
 }
 detail=false;msg="";chart=null;
 }else{msg=code==401?"Check token":"Offline "+code;}
 focus="";WatchUi.requestUpdate();
 }
 function move(delta){
 if(data==null || busy || diag){return;}chart=null;
 var n=data["rows"].size(),off=data["offset"];
 if(pos+delta<0){
 if(off>0){page(off-10,group,heading,true);}
 }else if(pos+delta>=n){
 if(off+n<data["total"]){page(off+n,group,heading,false);}
 }else{pos+=delta;}
 WatchUi.requestUpdate();
 }
 function start(){
 var n=data["rows"].size();
 if(n<=3){return 0;}
 return pos+3>n?n-3:pos;
 }
 function choose(){
 if(busy){return;}
 if(diag){diag=false;}else if(chart!=null){chart=null;}else if(detail){detail=false;}
 else if(data==null || data["rows"].size()==0){refresh();return;}
 else{
 var r=data["rows"][pos];
 if(r["group"]!=null && !r["group"].equals("")){page(0,r["group"],r["name"],false);return;}
 detail=true;
 }
 WatchUi.requestUpdate();
 }
 function back(){
 if(busy){return true;}
 if(diag){diag=false;}else if(chart!=null){chart=null;}else if(detail){detail=false;}
 else if(stack.size()>0){var rec=stack[stack.size()-1];stack=stack.slice(0,stack.size()-1);data=rec[0];pos=rec[1];group=rec[2];heading=rec[3];msg="";}
 else{return false;}
 WatchUi.requestUpdate();return true;
 }
 function selected(){return data!=null && data["rows"].size()>pos?data["rows"][pos]:null;}
 function history(hours){
 busy=fetch("history?id="+selected()["id"]+"&hours="+hours,method(:onChart));
 msg="Loading";WatchUi.requestUpdate();
 }
 function onChart(code,d){
 busy=false;lastCode=code;
 if(code==200 && d!=null){chart=d;detail=true;msg="";}else{msg="No history";}
 WatchUi.requestUpdate();
 }
 function togglePin(){
 var pins=Storage.getValue("pins");if(pins==null){pins=[];}
 var id=selected()["id"],next=[],found=false;
 for(var i=0;i<pins.size();i++){if(pins[i].equals(id)){found=true;}else{next.add(pins[i]);}}
 if(!found && next.size()<20){next.add(id);}
 Storage.setValue("pins",next);
 msg=found?"Unpinned":(pins.size()>=20?"20 pins max":"Pinned");WatchUi.requestUpdate();
 }
 function task(){
 var id=Storage.getValue("task");
 busy=fetch("tasks/"+id,method(:taskDone));
 }
 function taskDone(code,d){busy=false;msg=code==200?d["status"]:"Check gateway";WatchUi.requestUpdate();}
 function fit(dc,s,font,width){
 if(dc.getTextWidthInPixels(s,font)<=width){return s;}
 while(s.length()>0 && dc.getTextWidthInPixels(s+"...",font)>width){s=s.substring(0,s.length()-1);}
 return s+"...";
 }
 function line(dc,y,s,c,font){
 dc.setColor(c,Graphics.COLOR_TRANSPARENT);
 var width=dc.getWidth()*(y<20 || y>80?51:76)/100;
 dc.drawText(dc.getWidth()/2,dc.getHeight()*y/100,font,fit(dc,s,font,width),Graphics.TEXT_JUSTIFY_CENTER|Graphics.TEXT_JUSTIFY_VCENTER);
 }
 function onUpdate(dc){
 var d=data;
 dc.setColor(0xffffff,0x05070b);dc.clear();
 var w=dc.getWidth(), x=w/2, h=dc.getHeight();
 var tiny=Graphics.FONT_XTINY;
 dc.setColor(0xCOLOR,Graphics.COLOR_TRANSPARENT);
 dc.setPenWidth(5);
 dc.drawArc(x,h/2,x-9,Graphics.ARC_COUNTER_CLOCKWISE,67,113);
 dc.setPenWidth(1);
 if(diag){
 line(dc,23,"Connection",0xCOLOR,tiny);
 line(dc,41,"Last code "+lastCode,0xffffff,tiny);
 line(dc,55,d==null?"No cached data":age(d)+" since sync",0xffffff,tiny);
 line(dc,69,msg.equals("")?"Ready":msg,0xaaaaaa,tiny);return;
 }
 line(dc,15,"LABEL",0xCOLOR,tiny);
 if(d==null){
 dc.setColor(0x162332,Graphics.COLOR_TRANSPARENT);
 dc.fillRoundedRectangle(w*12/100,h*30/100,w*76/100,h*39/100,25);
 line(dc,41,busy?"Connecting":"WristLab",0xffffff,Graphics.FONT_MEDIUM);
 line(dc,56,msg,0xCOLOR,tiny);
 line(dc,82,"Hold UP to retry",0xabb6c6,tiny);
 return;
 }
 var rows=d["rows"];
 if(pos>=rows.size()){pos=0;detail=false;}
 if(!detail){
 var title=heading.equals("")?d["title"]:heading;
 if(heading.equals("") && "SLUG".equals("prometheus")){title="Scrape health";}
 if(heading.equals("Jobs") && "SLUG".equals("prometheus")){title="Scrape success";}
 if(d["total"]>3){
 var angle=47-((pos+d["offset"])*94/d["total"]);
 dc.setColor(0xCOLOR,Graphics.COLOR_TRANSPARENT);dc.setPenWidth(4);
 dc.drawArc(x,h/2,x-4,Graphics.ARC_COUNTER_CLOCKWISE,angle-6,angle+3);dc.setPenWidth(1);
 }
 line(dc,29,title,0xffffff,Graphics.FONT_SMALL);
 if(rows.size()==0){line(dc,55,"No entries",0xabb6c6,tiny);}
 var first=start();
 for(var i=0;first+i<rows.size() && i<3;i++){
 var r=rows[first+i],y=h*(44+i*13)/100;
 var margin=w*(i==2?14:9)/100;
 dc.setColor(first+i==pos?0x294057:0x151c27,Graphics.COLOR_TRANSPARENT);
 dc.fillRoundedRectangle(margin,y-h*55/1000,w-2*margin,h*11/100,16);
 dc.setColor(r["bad"]?0xff726a:0xCOLOR,Graphics.COLOR_TRANSPARENT);
 if(r["bad"]){
 dc.setPenWidth(3);dc.drawLine(margin+10,y-4,margin+18,y+4);dc.drawLine(margin+10,y+4,margin+18,y-4);dc.setPenWidth(1);
 }else if(r["name"].find("VM ")==0){dc.drawRectangle(margin+9,y-4,10,8);dc.drawLine(margin+12,y+6,margin+16,y+6);}
 else if(r["name"].find("CT ")==0){dc.drawRectangle(margin+10,y-5,9,10);dc.drawLine(margin+10,y,margin+18,y);}
 else{dc.fillCircle(margin+14,y,4);}
 var reading=r["value"];
 if("SLUG".equals("pbs") && r["note"]!=null && reading.find(" h")!=null){
 var hours=reading.substring(0,reading.length()-2).toFloat();
 if(hours>=48){reading=(hours/24).format("%.1f")+" d";}
 }
 var value=fit(dc,reading+(r["group"]!=null && !r["group"].equals("")?" >":""),tiny,w*34/100);
 dc.drawText(w-margin-13,y,tiny,value,Graphics.TEXT_JUSTIFY_RIGHT|Graphics.TEXT_JUSTIFY_VCENTER);
 dc.setColor(0xe3e8ef,Graphics.COLOR_TRANSPARENT);
 dc.drawText(margin+26,y,tiny,fit(dc,r["name"],tiny,w-2*margin-50-dc.getTextWidthInPixels(value,tiny)),Graphics.TEXT_JUSTIFY_LEFT|Graphics.TEXT_JUSTIFY_VCENTER);
 }
 }else{
 var item=rows[pos];
 if(chart!=null){
 line(dc,28,chart["info"],0xCOLOR,tiny);
 line(dc,38,chart["value"],0xffffff,tiny);
 var a=chart["points"];
 dc.setColor(0xCOLOR,Graphics.COLOR_TRANSPARENT);dc.setPenWidth(3);
 for(var t=1;t<a.size();t++){
 if(a[t-1]!=null && a[t]!=null){
 dc.drawLine(w/6+(t-1)*w*2/120,h*65/100-a[t-1]*h/500,w/6+t*w*2/120,h*65/100-a[t]*h/500);
 }}
 dc.setPenWidth(1);line(dc,74,chart["note"],0xffffff,tiny);return;
 }
 var name=item["name"];
 var split=name.length();
 while(split>1 && dc.getTextWidthInPixels(name.substring(0,split),tiny)>w*72/100){split--;}
 line(dc,split==name.length()?32:27,name.substring(0,split),0xffffff,tiny);
 if(split<name.length()){line(dc,37,name.substring(split,name.length()),0xffffff,tiny);}
 line(dc,49,item["value"],item["bad"]?0xff726a:0xCOLOR,Graphics.FONT_MEDIUM);
 line(dc,61,detail?item["info"]:(d["offset"]+pos+1)+" / "+d["total"],0xbac8db,tiny);
 var pts=item["points"];
 if(item["note"]!=null && !item["note"].equals("")){line(dc,72,item["note"],0xdddddd,tiny);}else if(detail && pts!=null && pts.size()>1){
 dc.setColor(0xCOLOR,Graphics.COLOR_TRANSPARENT);
 for(var j=1;j<pts.size();j++){
 dc.drawLine(x/2+x*(j-1)/pts.size(),x*147/100-pts[j-1]*x/600,x/2+x*j/pts.size(),x*147/100-pts[j]*x/600);
 }
 }
 }
 var elapsed=(Time.now().value()-d["time"])/60;
 line(dc,85,msg.equals("")?((pos+d["offset"]+(rows.size()==0?0:1))+"/"+d["total"]+"  "+age(d)):msg,elapsed>60?0xff726a:(elapsed>20?0xffb74d:0x73dba7),Graphics.FONT_XTINY);
 }
}
class Controls extends WatchUi.BehaviorDelegate {
 var v;
 function initialize(view){BehaviorDelegate.initialize();v=view;}
 function onNextPage(){v.move(1);return true;}
 function onPreviousPage(){v.move(-1);return true;}
 function onSelect(){v.choose();return true;}
 function onSwipe(e){
 var dir=e.getDirection();
 if(dir==WatchUi.SWIPE_UP){v.move(1);}
 else if(dir==WatchUi.SWIPE_DOWN){v.move(-1);}
 else if(dir==WatchUi.SWIPE_RIGHT){return v.back();}
 else{return false;}
 return true;
 }
 function onTap(e){
 if(v.busy){return true;}
 if(v.diag || v.detail || v.data==null){v.choose();return true;}
 var y=e.getCoordinates()[1]*100/System.getDeviceSettings().screenHeight;
 if(y>=38 && y<77){
 var k=v.start()+(y-38)/13;
 if(k<v.data["rows"].size()){v.pos=k;v.choose();}
 }else if(y>=77){v.refresh();}
 return true;
 }
 function onMenu(){
 if(v.busy){return true;}
 var menu=new WatchUi.Menu2({:title=>"WristLab"});
 var r=v.selected();
 menu.addItem(new WatchUi.MenuItem("Refresh",null,"refresh",null));
 if(r!=null && r["chart"]==true){
 menu.addItem(new WatchUi.MenuItem("Graph 1 hour",null,"1",null));
 menu.addItem(new WatchUi.MenuItem("Graph 24 hours",null,"24",null));
 menu.addItem(new WatchUi.MenuItem("Graph 7 days",null,"168",null));
 }
 if(r!=null && r["ops"]!=null && Properties.getValue("manage")){
 var ops=r["ops"];for(var i=0;i<ops.size();i++){menu.addItem(new WatchUi.MenuItem(ops[i],null,ops[i],null));}
 }
 if(Storage.getValue("task")!=null){menu.addItem(new WatchUi.MenuItem("Task status",null,"task",null));}
 if(r!=null){menu.addItem(new WatchUi.MenuItem("Pin / unpin",null,"pin",null));}
 if(v.group.equals("")){menu.addItem(new WatchUi.MenuItem("Favourites",null,"pins",null));}
 if("SLUG".equals("proxmox")){
 menu.addItem(new WatchUi.MenuItem("Sort by CPU",null,"cpu",null));
 menu.addItem(new WatchUi.MenuItem("Sort by RAM",null,"ram",null));
 menu.addItem(new WatchUi.MenuItem("Sort by name",null,"name",null));menu.addItem(new WatchUi.MenuItem("Sort by status",null,"status",null));}
 menu.addItem(new WatchUi.MenuItem("Connection",null,"diag",null));
 WatchUi.pushView(menu,new ActionMenu(v),WatchUi.SLIDE_UP);return true;}
 function onBack(){return v.back();}
}

class ActionMenu extends WatchUi.Menu2InputDelegate {
 var view;
 function initialize(v){Menu2InputDelegate.initialize();view=v;}
 function onSelect(item){
 WatchUi.popView(WatchUi.SLIDE_DOWN);
 var op=item.getId();
 if(op.equals("refresh")){view.refresh();return;}
 if(op.equals("task")){view.task();return;}
 if(op.equals("pin")){view.togglePin();return;}
 if(op.equals("pins")){view.page(0,"pins","Favourites",false);return;}
 if(op.equals("diag")){view.diag=true;WatchUi.requestUpdate();return;}
 if(op.equals("1") || op.equals("24") || op.equals("168")){view.history(op);return;}
 if(op.equals("cpu") || op.equals("ram") || op.equals("name") || op.equals("status")){Storage.setValue("sort",op);view.refresh();return;}
 var r=view.selected();
 WatchUi.pushView(new WatchUi.Confirmation(op+" "+r["name"]+" "+r["info"]+" "+r["note"]+"?"),new ConfirmAction(view,r["id"],op),WatchUi.SLIDE_UP);
 }
}
class ConfirmAction extends WatchUi.ConfirmationDelegate {
 var view,id,op;
 function initialize(v,i,o){ConfirmationDelegate.initialize();view=v;id=i;op=o;}
 function onResponse(response){
 if(response==WatchUi.CONFIRM_YES){
 view.msg="Sending";view.busy=true;
 Communications.makeWebRequest(Properties.getValue("baseUrl")+"/v2/SLUG/actions",{"id"=>id,"op"=>op,"nonce"=>id+Time.now().value().toString()},
 {:method=>Communications.HTTP_REQUEST_METHOD_POST,:headers=>{"Authorization"=>"Bearer "+Properties.getValue("token"),"Content-Type"=>Communications.REQUEST_CONTENT_TYPE_JSON},:responseType=>Communications.HTTP_RESPONSE_CONTENT_TYPE_JSON},method(:result));
 }
 return true;
 }
 function result(code,d){view.busy=false;if(code==200){Storage.setValue("task",d["task"]);}view.msg=code==200?d["status"]:"Check server "+code;WatchUi.requestUpdate();}
}
