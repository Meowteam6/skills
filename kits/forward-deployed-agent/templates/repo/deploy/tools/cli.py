"""Stage 1 entry point: scripts and the step skill call tools through this CLI.
python -m deploy.tools.cli create-tenant --customer acme --region us --env local"""
import argparse
import json
import os

from deploy.tools import sensitive

ACTOR = os.environ.get("DEPLOY_ACTOR", "agent:deploy")


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("create-tenant"); a.add_argument("--customer", required=True); a.add_argument("--region", required=True); a.add_argument("--env", default="local")
    q = sub.add_parser("query"); q.add_argument("--view", required=True); q.add_argument("--customer", required=True); q.add_argument("--env", default="local")
    r = sub.add_parser("rotate-secret"); r.add_argument("--ref", required=True); r.add_argument("--env", default="local"); r.add_argument("--approved-by")
    f = sub.add_parser("set-flag"); f.add_argument("--flag", required=True); f.add_argument("--env", default="local"); f.add_argument("--off", action="store_true"); f.add_argument("--approved-by")
    args = p.parse_args()
    if args.cmd == "create-tenant":
        out = sensitive.create_tenant(args.customer, args.region, args.env, ACTOR)
    elif args.cmd == "query":
        out = sensitive.db_readonly_query(args.view, args.customer, args.env, ACTOR)
    elif args.cmd == "rotate-secret":
        out = sensitive.rotate_secret(args.ref, args.env, ACTOR, args.approved_by)
    else:
        out = sensitive.set_flag(args.flag, args.env, not args.off, ACTOR, args.approved_by)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
