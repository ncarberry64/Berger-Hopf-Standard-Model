"""Verify the moving-region results and compare full refinements without evolving rays."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
import numpy as np

BASE="97edf50f7aabfa1dac24ab6f60a6d8849a253c5c"
TARGET=b.path("proper").with_name("two_circulations.json")


def summarize():
    hashes={}
    def require(x,label):
        b.require(x,"research dependency "+label)
    def read(tag):
        source=TARGET.with_name(tag+".json")
        raw=source.read_bytes().replace(b"\r\n",b"\n")
        doc=b.json.loads(raw)
        hashes[tag]=b.sha256(raw).hexdigest()
        if "sha256" in doc:
            require(b.sha256(source.with_suffix(".npz").read_bytes()).hexdigest()==doc["sha256"],tag)
        require(not doc.get("physical_prediction") and not doc.get("stability_proved"),tag+" scope")
        return doc
    def chain(*tags):
        return b.sha256("".join(hashes[t] for t in tags).encode()).hexdigest()
    norm=read("region_norm")
    window=read("resolution_windows_24")
    sky=read("passing_regions")
    full=read("sixth_free_drift_24")
    read("two_cap_charge")
    read("joint_allowance")
    require(sky["inputs_sha256_lf"]["allowance"]==hashes["joint_allowance"],"launch law")
    output={}
    for n,grid in ((16,50),(24,62)):
        key=str(n)
        source=f"fifth_return_{n}"
        fields=read(source)
        require(hashes[source]==norm["results"][key]["history_sha256_lf"],"projected rates")
        require(full["diagnostics"]["hashes"][f"rate{n}"]==hashes[source],"projection")
        read(f"fifth_drift_{n}")
        require(full["diagnostics"]["hashes"][f"drift{n}"]==hashes[f"fifth_drift_{n}"],"drift")
        read(f"fifth_bounds_{n}")
        tags=[f"fifth_{tag}_{n}" for tag in ("third","action2","optical2","double","action1","optical1")]
        for tag in tags:
            doc=read(tag)
            if tag==tags[-1]:
                parent=doc["inputs_sha256_lf"]
        require(fields["inputs_sha256_lf"]==b.sha256((parent+hashes[tags[-2]]+hashes[tags[-1]]).encode()).hexdigest(),
                "fifth drive")
        action=f"sixth_action_{n}"
        light=f"sixth_optical{grid}_{n}"
        solution=f"sixth_mean{grid}_{n}"
        pencil=f"fourth_optical_{n}"
        for tag in (action,light):
            meta=read(tag)
            require(meta["inputs_sha256_lf"]==hashes[source],"sixth drive")
            require(tuple(tuple(i["key"]) for i in meta["results"])==b.KEYS,tag)
        read(pencil)
        doc=read(solution)
        require(doc["inputs_sha256_lf"]==chain(source,action,light,pencil),"mean")
        mean=doc["diagnostics"]
        require(mean["linear_grid"]==[grid,mean["flight"]],"matched grid")
        radial=read(f"sixth_radial_{n}")
        require(radial["diagnostics"]["mean_npz_sha256"][f"mean{grid}"]==doc["sha256"],"radial")
        dip=read(f"sixth_dipole_{n}")
        require(dip["inputs_sha256_lf"]==hashes[source],"dipole")
        charged=read(f"tc_six_{n}")["results"][key]
        require(charged["mean_sha256_lf"]==hashes[solution],"charged cap")
        pair=charged["narrow"]
        def components(side):
            row=pair[side]["cases"]["16"]
            return np.array([row[str(k)]["change"][2] for k in (2,4,6)])
        u,v=components("high"),components("low")
        h=u+v
        tag=f"sixth_passing{grid}_{n}"
        read(tag)
        require(sky["inputs_sha256_lf"][key]==hashes[tag],"passing histories")
        def flow(label):
            row=sky["results"][key][label]["72"]["sum"]["details"]["cases"]["16"]
            return np.array(row["2"]["change"])+np.array(row["4"]["change"])
        base=mean["times"][0]
        near=radial["results"][-2]
        output[key]=dict(primary=n,grid=mean["linear_grid"],relative_energy_rotations=base["relative"],
            worst_product_balance=radial["results"][-1]["omitted_max"],isolated_inventory=base["triangle"]["inventory"],
            dipole=dip["diagnostics"]["runs"][0]["cases"][0]["magnitude"],
            scaled_solve=mean["solve"]["scaled"],population=mean["maxima"]["number_relative"],
            radial_comparison=[near["count"],radial["results"][-1]["count"]],
            scale_shear=[near["fields"][k] for k in ("u","q")],dropped_load_ratio=near["added_row_ratio"],
            currents=[u.sum(),v.sum()],combined_changes=h,percent_offset=-100*h[1:].sum()/h[0],
            optical_narrow=flow("narrow"),optical_bands=flow("wide")-flow("narrow"),
            inventory_gap=sky["results"][key]["narrow"]["72"]["sum"]["required"])
    require(window["diagnostics"]["fifth_history"]==hashes["fifth_return_24"],"clock")
    finite={}
    for tag,name in (("regional24","regions"),("refined24","refined"),("time24","time")):
        src=f"sixth_finite_{name}_24"
        rec=read(src)
        require(hashes[src]==full["diagnostics"]["hashes"][tag],"finite evolution")
        d=rec["diagnostics"]
        f=np.array([row["change"] for row in rec["results"]])
        drift=next(t for t in full["results"] if t["tag"]==tag)
        finite[tag]=dict(settings=d["parameters"][:3],current=f[:2,2],combined_current=f[:2,2].sum(),
              passing=f[:2,3:].sum(axis=0),band_flow=f[2:,4].sum()-f[:2,4].sum(),
              balance=max(abs(np.array(x["relative_constraints"])).max() for x in d["audit"]),
              dipole=d["checks"]["max_stage"][3],charge=d["checks"]["charge"],
              projected_norm_gain=drift["norm_gain"],slip=drift["relative_phase_change"])
    return b.f.fc.ref.plain(dict(checkpoint=BASE,sha256_lf=hashes,results=output,finite=finite,
            intervals=window["diagnostics"]["intervals"],contrast_floor=window["diagnostics"]["ratio"],
            assumptions=["Retarded occupied branch and two distinct overlap launches",
                 "Single active axis and complete simultaneous slices of the moving parent",
                 "Mean normal time for interval comparisons, optical time for projected rates and slip",
                 "The finite runs preserve the independently evaluated residuals"],
            stability_proved=False,formation_selected=False,full_nonlinear_solution=False,
            physical_prediction=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    args=b.arguments(__doc__)
    raw=summarize()
    if args.write:
        TARGET.write_bytes(raw)
    b.require(TARGET.read_bytes().replace(b"\r\n",b"\n")==raw,"regional summary")
    print("Verified",TARGET.name)
