# google_scholar_04/deploy.py
# -*- coding: utf-8 -*-
"""
AGENT ENGINEにエージェントをデプロイ（旧API互換：config=は使わない）
- 前提: google-cloud-aiplatform==1.111.x 系（agent_engines.create はトップレベル引数で受ける）
- コマンド例:
  python -m google_scholar_04.deploy --create
  python -m google_scholar_04.deploy --list
  python -m google_scholar_04.deploy --delete --resource_id=projects/xxx/locations/xxx/reasoningEngines/1234567890
"""

# deploy.py - Google Scholar Agent Deployment (Version 04)

import os
import re
import shlex
import subprocess
import vertexai
from absl import app, flags
from dotenv import load_dotenv

from vertexai import agent_engines
# AdkApp の import は不要（agent.py で既に使用済み）

# インポートパス: google_scholar_04パッケージから
# 相対インポートで対応
import sys
from pathlib import Path

# プロジェクトルートをPYTHONPATHに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from google_scholar_04.settings import Settings

FLAGS = flags.FLAGS
flags.DEFINE_string("project_id", None, "GCP project ID.")
flags.DEFINE_string("location", None, "GCP location.")
flags.DEFINE_string("bucket", None, "GCP bucket.")
flags.DEFINE_string("resource_id", None, "ReasoningEngine resource ID.")

flags.DEFINE_bool("list", False, "List all agents.")
flags.DEFINE_bool("create", False, "Create a new agent.")
flags.DEFINE_bool("delete", False, "Delete an existing agent.")
flags.mark_bool_flags_as_mutual_exclusive(["create", "delete"])


def create() -> None:
    """Creates an agent engine for Academic Research (Google Scholar) Agent."""
    # ✅ agent.py で既に AdkApp でラップ済みのものをインポート
    from google_scholar_04.agent import agent as adk_app
    
    # Agent Engine上にエージェントを作成
    try:
        # ✅ 古いAPIスタイル（v1.111.x）- トップレベル引数
        remote_agent = agent_engines.create(
            adk_app,  # ✅ 第一引数として直接渡す
            requirements=[
                "google-adk>=0.0.2,<2.0.0",
                "google-cloud-aiplatform[agent_engines,adk]>=1.111.0",
                "google-genai>=1.5.0,<2.0.0",
                "pydantic>=2.10.6,<3.0.0",
                "absl-py>=2.2.1,<3.0.0",
                "beautifulsoup4>=4.12.0,<5.0.0",
                "lxml>=4.9.0,<6.0.0",
                "requests>=2.31.0,<3.0.0",
                "pandas>=2.0.0,<3.0.0",
                "PyPDF2>=3.0.1",
                "pdfplumber>=0.10.3",
                "matplotlib>=3.5.0",
                "networkx>=3.0",
                "seaborn>=0.12.0",
                "cloudpickle==3.1.1",
                "python-dotenv>=1.0.0,<2.0.0",
            ],
            extra_packages=["google_scholar_04"],
        )
        print(f"✅ Created remote agent: {remote_agent.resource_name}")
        return remote_agent
        
    except Exception as e:
        print(f"❌ Create failed: {e}")
        # ... エラー処理
        raise


def extract_engine_id(resource_name: str) -> str:
    """Extract ENGINE_ID from resource name"""
    match = re.search(r"reasoningEngines/(\\d+)", resource_name)
    return match.group(1) if match else ""


def delete(resource_id: str) -> None:
    remote_agent = agent_engines.get(resource_id)
    remote_agent.delete(force=True)
    print(f"Deleted remote agent: {resource_id}")


def list_agents() -> None:
    remote_agents = agent_engines.list()
    template = """
{agent.name} ("{agent.display_name}")
- Create time: {agent.create_time}
- Update time: {agent.update_time}
"""
    remote_agents_str = "\n".join(template.format(agent=agent) for agent in remote_agents)
    print(f"All remote agents:\n{remote_agents_str}")


def _dump_re_logs(project: str, region: str, rid: str, freshness: str = "1h", limit: int = 200) -> None:
    """Fetch Reasoning Engine logs with RID filter"""
    if not project or not region or not rid:
        print("Missing project/region/rid for log fetch.")
        return
    
    kinds = ["stderr", "stdout", "builder"]
    for k in kinds:
        print(f"\n===== {k} (RID={rid}) =====")
        query = (
            f'logName="projects/{project}/logs/aiplatform.googleapis.com%2Freasoning_engine_{k}" '
            f'AND resource.type="aiplatform.googleapis.com/ReasoningEngine" '
            f'AND resource.labels.location="{region}" '
            f'AND resource.labels.reasoning_engine_id="{rid}"'
        )
        cmd = [
            "gcloud", "logging", "read", query,
            f"--project={project}",
            f"--freshness={freshness}",
            f"--limit={limit}",
            "--order=desc",
            "--format=value(timestamp,severity,resource.labels.reasoning_engine_id,textPayload,jsonPayload.message,protoPayload.line.message)",
        ]
        try:
            print(">>>", " ".join(shlex.quote(c) for c in cmd))
            out = subprocess.run(cmd, check=False, capture_output=True, text=True)
            if out.stdout:
                print(out.stdout.strip())
            if out.stderr:
                print("! STDERR from gcloud:", out.stderr.strip())
        except FileNotFoundError:
            print("gcloud not found. Ensure gcloud CLI is installed and on PATH.")


def _dump_re_logs_no_rid(project: str, region: str, freshness: str = "1h", limit: int = 200) -> None:
    """Fetch Reasoning Engine logs without RID filter"""
    kinds = ["stderr", "stdout", "builder"]
    for k in kinds:
        print(f"\n===== {k} (no RID filter) =====")
        query = (
            f'logName="projects/{project}/logs/aiplatform.googleapis.com%2Freasoning_engine_{k}" '
            f'AND resource.type="aiplatform.googleapis.com/ReasoningEngine" '
            f'AND resource.labels.location="{region}"'
        )
        cmd = [
            "gcloud", "logging", "read", query,
            f"--project={project}",
            f"--freshness={freshness}",
            f"--limit={limit}",
            "--order=desc",
            "--format=value(timestamp,severity,resource.labels.reasoning_engine_id,textPayload,jsonPayload.message,protoPayload.line.message)",
        ]
        try:
            print(">>>", " ".join(shlex.quote(c) for c in cmd))
            out = subprocess.run(cmd, check=False, capture_output=True, text=True)
            if out.stdout:
                print(out.stdout.strip())
            if out.stderr:
                print("! STDERR from gcloud:", out.stderr.strip())
        except FileNotFoundError:
            print("gcloud not found. Ensure gcloud CLI is installed and on PATH.")


def main(argv: list[str]) -> None:
    del argv  # 未使用引数の破棄
    load_dotenv()

    # 環境変数またはフラグからGCP設定を取得
    project_id = FLAGS.project_id or os.getenv("GOOGLE_CLOUD_PROJECT")
    location = FLAGS.location or os.getenv("GOOGLE_CLOUD_LOCATION")
    bucket = FLAGS.bucket or os.getenv("GOOGLE_CLOUD_STORAGE_BUCKET")

    print(f"\n📋 Configuration:")
    print(f"PROJECT: {project_id}")
    print(f"LOCATION: {location}")
    print(f"BUCKET: {bucket}")

    # 必須項目のチェック
    if not project_id:
        print("❌ Missing required environment variable: GOOGLE_CLOUD_PROJECT")
        return
    if not location:
        print("❌ Missing required environment variable: GOOGLE_CLOUD_LOCATION")
        return
    if not bucket:
        print("❌ Missing required environment variable: GOOGLE_CLOUD_STORAGE_BUCKET")
        return

    # Vertex AI初期化
    vertexai.init(project=project_id, location=location, staging_bucket=f"gs://{bucket}")

    print("\n✅ Vertex AI initialized")
    print(f"Packaging with extra_packages=['google_scholar_04']")

    # フラグに応じて処理を実行
    if FLAGS.list:
        list_agents()
    elif FLAGS.create:
        create()
    elif FLAGS.delete:
        if not FLAGS.resource_id:
            print("❌ resource_id is required for delete")
            return
        delete(FLAGS.resource_id)
    else:
        print("❌ Unknown command or no action specified")


if __name__ == "__main__":
    app.run(main)
