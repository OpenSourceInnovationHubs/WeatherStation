"""Light-weight synchronous client for OTT Hydromet addUPI."""
from __future__ import annotations

import logging
import os
import threading
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple
import requests

logger = logging.getLogger(__name__)

class OTTHydrometClient:
    """Encapsulates login / logout and session caching for addUPI."""

    _LOCK = threading.RLock()

    def __init__(self) -> None:
        baseurl = os.getenv("ADDUPI_BASE_URL")
        self.base_url: str = baseurl if baseurl else ""
        user = os.getenv("ADDUPI_USER")
        self._user: str = user if user else ""
        password = os.getenv("ADDUPI_PASSWORD")
        self._password: str = password if password else ""
        self._session_id: Optional[str] = os.getenv("ADDUPI_SESSION_ID")
        logger.info("OTTHydrometClient Initialized with " 
              +"ADDUPI_BASE_URL=%s, " 
              +"ADDUPI_USER=%s, " 
              +"ADDUPI_PASSWORD=%s, "
              +"ADDUPI_SESSION_ID=%s",
              self.base_url,
              self._user,
              'set' if self._password else 'not set',
              'set' if self._session_id else 'not set')

        if not self.base_url:
            raise RuntimeError("Environment variable ADDUPI_BASE_URL missing")

        self._sensors: List[Dict[str, str]] = []
        self._readings: List[Dict[str, str | float]] = []

    # ------------------------------------------------------------------ #
    # Public helpers
    # ------------------------------------------------------------------ #
    @property
    def session_id(self) -> Optional[str]:
        """Return the current session-id or None if not authenticated."""
        return self._session_id


    @property
    def is_authenticated(self) -> bool:
        """Return True if the client is authenticated (has a session-id)."""
        return bool(self._session_id)


    @property
    def sensors(self) -> List[Dict[str, str]]:
        """Flat list of TAGs (id, name, subclass)."""
        return list(self._sensors)


    def current_readings(
        self,
        *,
        force: bool = False,
        date_from: Optional[str] = None,
    ) -> List[Dict[str, str | float]]:
        """
        Return `[{id,name,subclass,value,timestamp}, …]`.

        * If *date_from* is **None**:
            * cached list is returned unless *force* is True.
            * when cache is empty or force is requested, _refresh_values()
              populates it with **current** values.
        * If *date_from* is given (string in addUPI format
          `YYYYMMDDTHH:MM:SS` or `YYYY-MM-DDTHH:MM:SS`):
            * the cache is bypassed and fresh data **at / after** that
              moment is returned.
        """
        if date_from is not None:
            return self._refresh_values(date_from=date_from)

        if force or not self._readings:
            self._readings = self._refresh_values()
        return list(self._readings)


    def check_connection(self) -> bool:
        """Cheap HEAD probe – does not require authentication."""
        try:
            resp = requests.head(self.base_url, timeout=5)
            return resp.ok
        except requests.RequestException as e:
            logger.error("OTTHydrometClient Error checking connection: %s", e)
            return False


    # ------------------------------------------------------------------ #
    # Authentication helpers
    # ------------------------------------------------------------------ #
    def login(self, *, timeout_s: int = 600) -> bool:
        """Perform login and cache the returned session-id."""
        if not all((self._user, self._password)):
            raise RuntimeError("ADDUPI_USER / ADDUPI_PASSWORD missing")

        params = {
            "function": "login",
            "user": self._user,
            "passwd": self._password,
            "timeout": timeout_s,
        }

        try:
            resp = requests.get(self.base_url, params=params, timeout=10)
            resp.raise_for_status()
        except requests.RequestException as e:
            logger.error("OTTHydrometClient Login Error: %s", e)
            return False

        session = self._parse_session_id(resp.text)
        if session:
            with self._LOCK:
                self._session_id = session.strip()
                os.environ["ADDUPI_SESSION_ID"] = self._session_id
            # fetch sensor catalogue right after successful login
            self._fetch_sensors()
            return True
        logger.error("OTTHydrometClient Login failed: No session ID in response")
        return False


    def logout(self) -> bool:
        """Invalidate current session on the server and locally."""
        with self._LOCK:
            if not self._session_id:
                return True  # nothing to do

            params = {"function": "logout", "session-id": self._session_id}
            try:
                resp = requests.get(self.base_url, params=params, timeout=10)
                resp.raise_for_status()
            except requests.RequestException as e:
                logger.warning("OTTHydrometClient Logout Error: %s", e)
                return False

            self._session_id = None
            os.environ.pop("ADDUPI_SESSION_ID", None)
            self._sensors = []
            return True


    def recreate_session(self) -> bool:
        """Force a fresh session (logout → login)."""
        self.logout()
        ok = self.login()
        return ok


    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _fetch_sensors(self, *, depth: int = 3) -> bool:
        """Populate ``self._sensors`` by traversing addUPI config tree."""
        if not self._session_id:
            self._sensors = []
            logger.error("OTTHydrometClient Cannot fetch sensors: No session")
            return False

        params = {
            "function": "getconfig",
            "session-id": self._session_id,
            "depth": depth,
        }
        try:
            resp = requests.get(self.base_url, params=params, timeout=15)
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
        except (requests.RequestException, ET.ParseError) as e:
            logger.error("OTTHydrometClient Error fetching sensors: %s", e)
            self._sensors = []
            return False

        flat: List[Dict[str, str]] = []
        # iterate over all elements and pick those with class="TAG"
        for elem in root.iter():
            if elem.attrib.get("class") == "TAG":
                flat.append(
                    {
                        "id": elem.attrib.get("id",""),
                        "name": elem.attrib.get("name",""),
                        "subclass": elem.attrib.get("subclass",""),
                    }
                )
        self._sensors = flat
        return bool(flat)


    def _refresh_values(
        self,
        *,
        date_from: Optional[str] = None,
    ) -> List[Dict[str, str | float]]:
        """Return a freshly pulled values list (does **not** inspect cache)."""
        if not (self._session_id and self._sensors):
            logger.warning("OTTHydrometClient Cannot refresh values: No session or sensors")
            return []

        fresh: List[Dict[str, str | float]] = []
        for sensor in self._sensors:
            val, ts = self._get_single_value(sensor["id"], date_from=date_from)
            if val is None:
                continue
            fresh.append(
                {
                    "id": sensor["id"],
                    "name": sensor["name"],
                    "subclass": sensor["subclass"],
                    "value": val,
                    "timestamp": ts,
                }
            )
        return fresh


    def _get_single_value(
        self,
        sensor_id: str,
        *,
        date_from: Optional[str] = None,
    ) -> Tuple[Optional[float], Optional[str]]:
        params = {
            "function": "getdata",
            "session-id": self._session_id,
            "id": sensor_id,
            "slots": 1,
        }
        if date_from is not None:
            # accept ISO with dashes or without → strip non-digit/non-T
            cleaned = date_from.replace("-", "")
            params["date"] = cleaned
        try:
            root = ET.fromstring(
                requests.get(self.base_url, params=params, timeout=10).text
            )
            v_elem = root.find(".//v")
            if v_elem is None:
                return None, None
            value_txt = v_elem.text
            ts = v_elem.attrib.get("t")
            value = float(value_txt) if value_txt is not None else None
            return value, ts
        except (requests.RequestException, ET.ParseError, ValueError) as e:
            logger.error("OTTHydrometClient Error fetching value for sensor %s: %s", sensor_id, e)
            return None, None


    # ------------------------------------------------------------------ #
    # helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _parse_session_id(xml_text: str) -> Optional[str]:
        """Extract <string>SESSIONID</string> from addUPI XML login reply."""
        try:
            root = ET.fromstring(xml_text)
            elem = root.find(".//string")
            return elem.text if elem is not None else None
        except ET.ParseError as e:
            logger.warning("OTTHydrometClient Error parsing session ID: %s", e)
            return None
