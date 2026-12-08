"""Upload V3 results to a private Hugging Face dataset (pods are temporary).
Usage: python hf_upload_v3.py <local path> <path in repo>   (file or folder)
Needs HF_TOKEN with write access (RunPod env). Repo: HF_RESULTS_REPO or <your account>/ontology-reflection-results."""
import os, sys
from huggingface_hub import HfApi
tok = os.environ.get("HF_TOKEN") or sys.exit("HF_TOKEN missing (set it in the RunPod env override, write access)")
api = HfApi(token=tok); user = api.whoami()["name"]
repo = os.environ.get("HF_RESULTS_REPO", f"{user}/ontology-reflection-results")
api.create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
src, dst = sys.argv[1], sys.argv[2]
if os.path.isdir(src): api.upload_folder(folder_path=src, path_in_repo=dst, repo_id=repo, repo_type="dataset", commit_message=f"upload {dst}")
else: api.upload_file(path_or_fileobj=src, path_in_repo=dst, repo_id=repo, repo_type="dataset", commit_message=f"upload {dst}")
print(f"uploaded {src} -> https://huggingface.co/datasets/{repo}/tree/main/{dst}", flush=True)
