(:test)
function freshData(logger){
 return age({"time"=>Toybox.Time.now().value()}).equals("0m");
}
(:test)
function staleData(logger){
 return age({"time"=>Toybox.Time.now().value()-3600}).equals("Stale 60m");
}
class TestList extends Dashboard {
 function initialize(){
 View.initialize();
 data={"offset"=>0,"total"=>4,"rows"=>[{"name"=>"A"},{"name"=>"B"},{"name"=>"C"},{"name"=>"D"}]};
 }
}
class SampleGesture {
 var direction;
 function initialize(d){direction=d;}
 function getDirection(){return direction;}
 function getCoordinates(){return [195,Toybox.System.getDeviceSettings().screenHeight*57/100];}
}
(:test)
function swipeAndTap(logger){
 var v=new TestList();
 var c=new Controls(v);
 c.onSwipe(new SampleGesture(Toybox.WatchUi.SWIPE_UP));
 if(v.start()!=1){return false;}
 c.onTap(new SampleGesture(0));
 if(!v.detail || v.pos!=2){return false;}
 c.onSwipe(new SampleGesture(Toybox.WatchUi.SWIPE_RIGHT));
 c.onSwipe(new SampleGesture(Toybox.WatchUi.SWIPE_DOWN));
 return !v.detail && v.pos==1;
}
(:test)
function backToHost(logger){
 var v=new TestList();
 var original=v.data;
 v.pos=2;v.nextGroup="host2";v.nextHeading="pve";
 v.done(200,{"offset"=>0,"total"=>1,"rows"=>[{"name"=>"VM"}],"title"=>"1 item","time"=>1});
 return v.back() && v.pos==2 && v.data==original && v.group.equals("");
}

(:test)
function nestedReturn(logger){
 var v=new TestList();
 v.pos=1;
 v.nextGroup="hosts";v.nextHeading="Hosts";
 v.done(200,{"offset"=>0,"total"=>1,"rows"=>[{"name"=>"Node"}],"title"=>"1 item","time"=>1});
 v.nextGroup="node";v.nextHeading="Guest";
 v.done(200,{"offset"=>0,"total"=>1,"rows"=>[{"name"=>"Guest"}],"title"=>"1 item","time"=>1});
 return v.back() && v.group.equals("hosts") && v.back() && v.pos==1;
}
(:test)
function preserveSelection(logger){
 var v=new TestList();
 v.group="hosts";v.nextGroup="hosts";v.focus="keep";
 v.done(200,{"offset"=>0,"total"=>2,"rows"=>[{"id"=>"first"},{"id"=>"keep"}],"title"=>"2 items","time"=>1});
 return v.pos==1 && v.stack.size()==0;
}
