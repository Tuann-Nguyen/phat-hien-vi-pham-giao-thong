"""Dataset split/provenance audit tests, using artificial byte fixtures."""
import csv
import hashlib
from pathlib import Path
import tempfile
import unittest
import yaml

from scripts.validate_dataset import validate


class DatasetAuditTests(unittest.TestCase):
    fields=["image_path","source_video","split","sha256","license","source_url"]

    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.rows=[]
        for i,split in enumerate(["train","val","test"]):
            image=self.root/f"fixture-{i}.jpg";image.write_bytes(f"artificial-frame-{i}".encode())
            self.rows.append({"image_path":image.name,"source_video":f"source-{i}","split":split,
                              "sha256":hashlib.sha256(image.read_bytes()).hexdigest(),
                              "license":"synthetic-fixture","source_url":"https://example.invalid/synthetic"})

    def audit(self, fields=None, data_yaml=None):
        path=self.root/"manifest.csv"
        with path.open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=fields or self.fields,extrasaction="ignore")
            writer.writeheader();writer.writerows(self.rows)
        return validate(path,data_yaml)

    def yaml_spec(self):
        spec={"path":str(self.root),"names":["car","motorcycle"]}
        for row in self.rows:
            split=row["split"]
            (self.root/f"{split}.txt").write_text(str(self.root/row["image_path"])+"\n",encoding="utf-8")
            spec[split]=f"{split}.txt"
        path=self.root/"data.yaml";path.write_text(yaml.safe_dump(spec),encoding="utf-8")
        return path,spec

    def test_valid_source_grouped_splits(self):
        result=self.audit()
        self.assertTrue(result["valid"],result)
        self.assertEqual(result["counts"],{"train":1,"val":1,"test":1})

    def test_same_source_in_train_and_test_rejected(self):
        self.rows[2]["source_video"]=self.rows[0]["source_video"]
        self.assertFalse(self.audit()["valid"])

    def test_exact_duplicate_across_splits_rejected(self):
        self.rows[2]["image_path"]=self.rows[0]["image_path"]
        self.rows[2]["sha256"]=self.rows[0]["sha256"]
        self.assertFalse(self.audit()["valid"])

    def test_missing_license_rejected(self):
        self.rows[0]["license"]=""
        self.assertFalse(self.audit()["valid"])

    def test_missing_source_url_rejected(self):
        self.rows[0]["source_url"]=" "
        self.assertFalse(self.audit()["valid"])

    def test_tampered_image_rejected(self):
        (self.root/self.rows[0]["image_path"]).write_bytes(b"changed")
        self.assertFalse(self.audit()["valid"])

    def test_missing_image_rejected(self):
        self.rows[0]["image_path"]="not-present.jpg"
        self.assertFalse(self.audit()["valid"])

    def test_invalid_split_rejected(self):
        self.rows[0]["split"]="testing"
        self.assertFalse(self.audit()["valid"])

    def test_empty_test_split_rejected(self):
        self.rows=self.rows[:2]
        self.assertFalse(self.audit()["valid"])

    def test_missing_required_column_rejected(self):
        self.assertFalse(self.audit(fields=[f for f in self.fields if f!="source_video"])["valid"])

    def test_yaml_exact_membership_passes(self):
        path,_=self.yaml_spec()
        self.assertTrue(self.audit(data_yaml=path)["valid"])

    def test_yaml_swapped_splits_cannot_hide_behind_good_manifest(self):
        path,spec=self.yaml_spec();spec["train"],spec["test"]=spec["test"],spec["train"]
        path.write_text(yaml.safe_dump(spec),encoding="utf-8")
        self.assertFalse(self.audit(data_yaml=path)["valid"])

    def test_yaml_extra_unlisted_image_rejected(self):
        path,_=self.yaml_spec()
        extra=self.root/"unlisted.jpg";extra.write_bytes(b"extra")
        with (self.root/"train.txt").open("a",encoding="utf-8") as file: file.write(str(extra)+"\n")
        self.assertFalse(self.audit(data_yaml=path)["valid"])

    def test_yaml_non_object_rejected(self):
        path=self.root/"bad.yaml";path.write_text("- train\n- test\n",encoding="utf-8")
        self.assertFalse(self.audit(data_yaml=path)["valid"])


if __name__=="__main__": unittest.main()
