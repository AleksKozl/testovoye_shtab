from __future__ import annotations

import logging

from django.conf import settings
from elasticsearch import Elasticsearch, NotFoundError

logger = logging.getLogger(__name__)


class TaskSearchClient:
    """Клиент ElasticSearch для индекса задач"""

    def __init__(self):
        hosts = settings.ELASTICSEARCH["HOSTS"]
        self.index_name = settings.ELASTICSEARCH["INDEX_TASKS"]
        self.es = Elasticsearch(
            hosts,
            request_timeout=30,
            retry_on_timeout=True,
        )

    def ensure_index(self) -> None:
        """Создаёт индекс, если его нет"""
        if self.es.indices.exists(index=self.index_name):
            logger.info(f"Индекс {self.index_name} уже существует")
            return

        body = {
            "settings": {
                "analysis": {
                    "analyzer": {
                        "title_analyzer": {
                            "type": "standard",
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "title": {"type": "text", "analyzer": "title_analyzer"},
                    "task_id": {"type": "keyword"},
                }
            },
        }

        try:
            self.es.indices.create(index=self.index_name, body=body)
            logger.info(f"Создан Elasticsearch индекс {self.index_name}")
        except Exception as e:
            logger.error(f"Ошибка создания индекса {self.index_name}: {e}")
            raise

    def index_task(self, task_id: int, title: str) -> None:
        """Индексирует задачу по названию"""
        doc = {
            "task_id": str(task_id),
            "title": title,
        }
        try:
            response = self.es.index(
                index=self.index_name, id=str(task_id), document=doc
            )
            logger.info(
                f"Задача {task_id} проиндексирована в Elasticsearch: {
                    response.get('result')
                }"
            )
        except Exception as e:
            logger.error(f"Ошибка индексации задачи {task_id}: {e}")

    def delete_task(self, task_id: int) -> None:
        try:
            self.es.delete(index=self.index_name, id=str(task_id))
            logger.info(f"Задача {task_id} удалена из Elasticsearch")
        except NotFoundError:
            logger.info(f"Задача {task_id} не найдена в Elasticsearch для удаления")
            return
        except Exception as e:
            logger.error(f"Ошибка удаления задачи {task_id}: {e}")

    def search(self, query: str) -> list[int]:
        """Возвращает список task_id"""
        logger.info(f"Поиск в Elasticsearch по запросу: '{query}'")
        try:
            result = self.es.search(
                index=self.index_name,
                body={
                    "query": {
                        "match": {
                            "title": {
                                "query": query,
                                "operator": "and",
                            }
                        }
                    }
                },
            )
            total = (
                result["hits"]["total"]["value"]
                if isinstance(result["hits"]["total"], dict)
                else result["hits"]["total"]
            )
            logger.info(f"Результат Elasticsearch поиска: найдено {total} совпадений")
        except Exception as e:
            logger.error(f"Ошибка Elasticsearch поиска: {e}")
            return []

        hits = result.get("hits", {}).get("hits", [])
        logger.info(f"Найдено совпадений в Elasticsearch: {len(hits)}")
        return [int(hit["_id"]) for hit in hits]
