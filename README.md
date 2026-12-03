# VeriAIAgents Python Partner Preview SDK

This source distribution contains the Python SDK, frozen schema snapshots,
focused tests and runnable examples. It is a Partner Preview, not a production
readiness or live-ledger claim. Python 3.12 is required.

See the VeriAIAgents SDK documentation for installation, API and CLI details,
configured trust-anchor requirements, fail-closed BTR limitations and migration
notes. From this source tree, `examples/partner_preview_offline.py` exercises the
SDK with synthetic certificates and mocked service responses; it makes no network
requests. Configure an independently trusted agent-certificate root before using
agent trust evaluation. The SDK does not acquire SPIRE workload credentials.
