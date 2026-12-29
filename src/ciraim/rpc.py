import queue
from typing import TypedDict

import requests
from pypresence import Presence
from pypresence.types import ActivityType


class RPCUpdate(TypedDict):
    activity_type: ActivityType | None
    state: str | None
    details: str | None
    large_image: str | None
    large_text: str | None
    small_image: str | None
    small_text: str | None
    start: int | None
    end: int | None


rpc_queue: queue.Queue[RPCUpdate] = queue.Queue()


def discord_rpc_worker(client_id: str):
    try:
        rpc = Presence(client_id)
        rpc.connect()

    except Exception as e:
        print("Failed to connect to Discord RPC")
        print(e)

    while True:
        payload = rpc_queue.get()
        if payload["large_image"] is not None:
            try:
                response = requests.get(payload["large_image"])
                response.raise_for_status()
            except Exception as e:
                print("Failed to fetch large image")
                print(e)

                payload["large_image"] = "ciraim_logo"
                payload["small_image"] = None

        try:
            rpc.update(**payload)
        except Exception as e:
            print("Failed to update Discord RPC")
            print(e)
