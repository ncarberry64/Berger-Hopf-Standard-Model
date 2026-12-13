"""Public science order, data authority and retained local asset contracts."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MUSEUM = ROOT / "museum"


def test_public_order_connects_geometry_particles_cosmology_and_predictive_tests():
    page = (MUSEUM / "app/page.tsx").read_text(encoding="utf-8")
    positions = [page.index(token) for token in ('id="potential"', '<BHSMScaleSlices />', '<MuseumVisitorGuide />', '<MuseumEvidenceGuide />', '<ExhibitReview id="potential" />', '<BHSMLifecycle motion={motion} setMotion={setMotion} />', '<BergerHopf motion={motion} setMotion={setMotion} />', '<UnificationConsole motion={motion} setMotion={setMotion} />', '<PrototypeScience motion={motion} setMotion={setMotion} />', 'id="cosmology-original"', 'id="other-work"', '<ScienceGallery motion={motion} />', 'id="research-exhibit"', 'id="details"', 'id="creator"', '<footer id="museum-exit">')]
    assert positions == sorted(positions)
    hero = page[positions[0]:page.index('<BHSMLifecycle ')]
    assert 'aria-labelledby="bhsm-scale-title"' in hero
    assert "ParticleLifecycle" not in page
    review = (MUSEUM / "app/exhibit-review.tsx").read_text(encoding="utf-8")
    assert "entry.scope" in review and "entry.sources" in review
    guide = json.loads((MUSEUM / "public/ai/index.json").read_text(encoding="utf-8"))
    assert any("conditional results" in rule and "historical numerical screens" in rule for rule in guide["reading_rules"])
    atlas = (MUSEUM / "app/bhsm-scale-slices.tsx").read_text(encoding="utf-8")
    assert '<h1 id="bhsm-scale-title">BHSM Scale Atlas</h1>' in atlas
    assert "not a first-principles derivation of the Standard Model" in atlas
    assert "<EngineHero" not in page
    assert "GeometryField" not in hero and "ChildrenOfBHSM" not in hero
    assert "FULL_BHSM_COMPLETE = FALSE" in page
    assert page.count('id="research-exhibit"') == 1
    assert "Citation metadata" in page
    assert "0009-0000-6650-3485" in page


def test_science_panels_show_values_and_qualifications_without_hidden_details():
    gallery = " ".join((MUSEUM / "app/science-gallery.tsx").read_text(encoding="utf-8").split())
    assert "gallery.lay" in gallery
    assert "Published reference" in gallery
    assert "COMPARISON ONLY" in gallery
    assert "uncertainty_text" in gallery and "ref.source" in gallery
    assert "not a statistical significance" in json.loads((ROOT / "data/museum/bhsm_sandbox_comparison_20260902.json").read_text(encoding="utf-8"))["difference_definition"]
    assert "comparison-pair" in gallery
    assert "<table>" in gallery
    assert "<select" in gallery
    assert "θ23 tension" in gallery
    for group in ("families", "forces", "quarks", "neutrinos", "higgs"):
        assert f"id: '{group}'" in gallery


def test_sandbox_pairs_are_complete_source_bound_and_comparison_only():
    path = ROOT / "data/museum/bhsm_sandbox_comparison_20260902.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["classification"] == "COMPARISON_ONLY"
    assert data["physical_prediction"] is False
    assert data["reference_is_independently_verified_measurement"] is False
    source = ROOT / data["source"]["path"]
    assert hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == data["source"]["sha256"]
    assert len(data["rows"]) == 10
    assert len(data["qualitative_sentinels"]) == 4
    rows = {row["id"]: row for row in data["rows"]}
    assert rows["atmospheric-angle"]["bhsm"] == 0.543784
    assert rows["atmospheric-angle"]["reference"] == 0.470
    assert rows["higgs"]["bhsm"] == 123.085
    assert rows["higgs"]["reference"] == 125.20
    for row in data["rows"]:
        assert abs(100*(row["bhsm"]-row["reference"])/row["reference"]) < 20
    assert json.loads((MUSEUM / "public/data/sandbox-comparison.json").read_text(encoding="utf-8")) == data
    assert json.loads((MUSEUM / "app/sandbox-comparison.json").read_text(encoding="utf-8")) == data
    gallery = (MUSEUM / "app/science-gallery.tsx").read_text(encoding="utf-8")
    assert "from './sandbox-comparison.json'" in gallery
    assert "from '../public/" not in gallery


def test_comparison_snapshot_is_not_an_upstream_scientific_dependency():
    forbidden = ("bhsm_sandbox_comparison_20260902", "sandbox-comparison.json", "sandbox_comparison_source_2026-09-02")
    for path in (ROOT / "src").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not any(token in text for token in forbidden), path


def test_research_and_cosmology_labels_and_motion_fallbacks_are_explicit():
    page = (MUSEUM / "app/page.tsx").read_text(encoding="utf-8")
    exhibits = (MUSEUM / "app/exhibits.ts").read_text(encoding="utf-8")
    assert "Real experimental data · CMS Open Data" in page
    assert "Continuous conceptual animation" in page
    assert '<ExhibitReview id="cosmology-original" />' in page
    guide = json.loads((MUSEUM / "public/ai/index.json").read_text(encoding="utf-8"))
    original = next(entry for entry in guide["exhibits"] if entry["id"] == "cosmology-original")
    assert "not a sky map, current numerical fit or demonstrated physical cosmic cycle" in original["scope"]
    assert "cosmologyExhibit.seen" in page
    assert '<CosmologyRealization motion={motion} setMotion={setMotion}' in page
    assert '<CosmicEnclosure motion={motion}' in page
    cosmology = (MUSEUM / "app/cosmology-update.tsx").read_text(encoding="utf-8")
    assert "A coherent supernova residual is not established." in cosmology
    force = (MUSEUM / "app/force-geometry.tsx").read_text(encoding="utf-8")
    assert 'aria-label="Five geometric studies"' in force
    assert "Gravity is distinct from electromagnetism." in force
    assert "useSceneClock(motion && playing)" in force
    assert "prefers-reduced-motion" in page
    assert "onError={() => setFailedSource(desired)}" in page
    assert "ASSET_REVISION" in page
    assert "Simulated particle spectrum" not in exhibits
    assert "CMS Open Data Record 303" in exhibits
    assert "10.20944/preprints202601.1427.v1" in exhibits
    assert (MUSEUM / "public/bhsm-symbol.svg").is_file()
    assert (MUSEUM / "public/data/cms-four-vector-sample.json").is_file()
    assert "sandbox-comparison.json" in (MUSEUM / "scripts/sync-assets.mjs").read_text(encoding="utf-8")


def test_published_references_cover_each_comparison_and_remain_external():
    data=json.loads((ROOT / 'data/museum/experimental_references_20260907.json').read_text(encoding='utf-8'))
    snapshot=json.loads((ROOT / 'data/museum/bhsm_sandbox_comparison_20260902.json').read_text(encoding='utf-8'))
    assert {r['id'] for r in data['comparisons']} == {r['id'] for r in snapshot['rows']}
    for row in data['comparisons']:
        assert row['source'].startswith('https://') and row['convention'] and row['uncertainty_text']
        if row['lower'] is not None:
            assert row['lower'] <= row['value'] <= row['upper']
    for relative in ('app/reference-data.json', 'public/data/reference-data.json'):
        assert json.loads((MUSEUM / relative).read_text(encoding='utf-8')) == data
    for path in (ROOT / 'src').rglob('*.py'):
        text=path.read_text(encoding='utf-8')
        assert 'experimental_references_20260907' not in text and 'reference-data.json' not in text
