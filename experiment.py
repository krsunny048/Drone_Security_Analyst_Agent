from analyst import sample, initial, reduce_frame
import app, tempfile, time, pathlib, statistics

if __name__=="__main__":
    for name in ("night","brief","day"):
        baseline=[]
        state=initial()
        for t in range(24):
            f=sample(name,t)
            reduce_frame(state,f,5)
            if f["location"]=="Main gate" and "person" in f["description"] and f["capturedAt"][11:13] in ("23","00"):
                baseline.append(t)
        print(name,baseline,[(a["rule"],a["triggerTick"]) for a in state["alerts"]])
    with tempfile.TemporaryDirectory() as tmp:
        app.DB=str(pathlib.Path(tmp)/"bench.sqlite")
        app.setup()
        for n in (10,100):
            start=time.perf_counter()
            for _ in range(n):
                rid=app.create(app.Run())["id"]
                for t in range(23):
                    with app.database(True) as db:
                        app.step(db,app.lookup(db,rid))
            rate=n*24/(time.perf_counter()-start)
            results=[]
            for _ in range(100):
                start=time.perf_counter()
                assert len(app.search(rid,"truck",None,None,-1,50)["items"])==9
                results.append((time.perf_counter()-start)*1000)
            print(n,"new patrols",round(rate,1),"frames/s",round(statistics.median(results),3),"ms median search")

