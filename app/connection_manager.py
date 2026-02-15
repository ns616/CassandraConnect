"""Connection storage and Cassandra client wrapper."""
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional

from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider  # optional, for future auth


@dataclass
class ConnectionConfig:
    name: str
    host: str
    port: int

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ConnectionConfig":
        return cls(
            name=d.get("name", ""),
            host=d.get("host", "127.0.0.1"),
            port=int(d.get("port", 9042)),
        )


CONNECTIONS_FILE = Path(__file__).resolve().parent.parent / "connections.json"


def load_connections() -> list[ConnectionConfig]:
    if not CONNECTIONS_FILE.exists():
        return []
    try:
        data = json.loads(CONNECTIONS_FILE.read_text())
        return [ConnectionConfig.from_dict(c) for c in data.get("connections", [])]
    except (json.JSONDecodeError, KeyError):
        return []


def save_connections(configs: list[ConnectionConfig]) -> None:
    CONNECTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONNECTIONS_FILE.write_text(
        json.dumps({"connections": [c.to_dict() for c in configs]}, indent=2)
    )


class CassandraClient:
    """Thin wrapper over cassandra-driver Cluster and Session."""

    def __init__(self) -> None:
        self._cluster: Optional[Cluster] = None
        self._session = None
        self._config: Optional[ConnectionConfig] = None

    @property
    def is_connected(self) -> bool:
        return self._cluster is not None

    @property
    def config(self) -> Optional[ConnectionConfig]:
        return self._config

    def connect(self, config: ConnectionConfig) -> None:
        self.disconnect()
        self._cluster = Cluster(
            contact_points=[config.host],
            port=config.port,
        )
        self._session = self._cluster.connect()
        self._config = config

    def disconnect(self) -> None:
        if self._cluster:
            try:
                self._cluster.shutdown()
            except Exception:
                pass
            self._cluster = None
            self._session = None
            self._config = None

    def set_keyspace(self, keyspace: str) -> None:
        if self._session:
            self._session.set_keyspace(keyspace)

    def get_keyspaces(self) -> list[str]:
        if not self._cluster:
            return []
        return sorted(self._cluster.metadata.keyspaces.keys())

    def get_tables(self, keyspace: str) -> list[str]:
        if not self._cluster:
            return []
        ks = self._cluster.metadata.keyspaces.get(keyspace)
        if not ks:
            return []
        return sorted(ks.tables.keys())

    def get_keyspace_metadata(self, keyspace: str) -> Optional[object]:
        if not self._cluster:
            return None
        return self._cluster.metadata.keyspaces.get(keyspace)

    def get_table_metadata(self, keyspace: str, table: str) -> Optional[object]:
        ks = self.get_keyspace_metadata(keyspace)
        if not ks:
            return None
        return ks.tables.get(table)

    def execute(self, query: str, timeout: float = 10.0):
        if not self._session:
            raise RuntimeError("Not connected")
        return self._session.execute(query, timeout=timeout)

    def execute_async(self, query: str, timeout: float = 10.0):
        if not self._session:
            raise RuntimeError("Not connected")
        return self._session.execute_async(query, timeout=timeout)
