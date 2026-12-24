import MapKit
let P:[(String,Double,Double)]=[("Mayrhofen",47.16716,11.86293),("Kitzbuehel",47.44637,12.39215),("Zermatt",46.02126,7.74912),("Truckee",39.32796,-120.18325),("Niseko",42.808,140.684),("Are",63.39909,13.082),("Aviemore",57.19533,-3.8257),("Granada",37.18817,-3.60667),("London",51.50853,-0.12574),("Madrid",40.4165,-3.70256),("Paris",48.85341,2.3488),("Dubai",25.07725,55.30927),("Miami",25.77427,-80.19366)]
@available(macOS 15.0,*) func go() async {
 for p in P { let c=CLLocationCoordinate2D(latitude:p.1,longitude:p.2)
  let r=MKLocalPointsOfInterestRequest(center:c,radius:25000); r.pointOfInterestFilter = .init(including:[.skiing])
  do { let x=try await MKLocalSearch(request:r).start(); print(p.0,x.mapItems.count,x.mapItems.prefix(5).map{ "\($0.name ?? "?") \(Int(CLLocation(latitude:c.latitude,longitude:c.longitude).distance(from:$0.placemark.location!)/1000))km" }) } catch { print(p.0,"ERR",(error as NSError).domain,(error as NSError).code) } } }
if #available(macOS 15.0,*) { let s=DispatchSemaphore(value:0); Task.detached{ await go(); exit(0) }; RunLoop.main.run(until:Date()+50); _=s }
