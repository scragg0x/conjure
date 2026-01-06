from .base import BaseDocument, DocumentMeta, ObjectIdField
from .exceptions import OperationError
from .query import Query
import pymongo.errors

__all__ = ['Document', 'EmbeddedDocument']


class Document(BaseDocument):


    id = ObjectIdField(db_field='_id')
    objects = Query(None, None)

    def save(self, insert=False):
        self.validate()

        doc = self.to_mongo()

        try:
            collection = self.__class__.objects._collection

            if insert:
                result = collection.insert_one(doc)
                object_id = result.inserted_id
            else:
                if '_id' in doc:
                    object_id = doc['_id']
                    collection.replace_one({'_id': object_id}, doc, upsert=True)
                else:
                    result = collection.insert_one(doc)
                    object_id = result.inserted_id
        except pymongo.errors.PyMongoError as err:
            raise OperationError(str(err))

        self['id'] = object_id

    def delete(self):
        #noinspection PyUnresolvedReferences
        object_id = self._fields['id'].to_mongo(self.id)

        try:
            self.__class__.objects.filter_by(id=object_id).delete()
        except pymongo.errors.PyMongoError as err:
            raise OperationError(str(err))

    def reload(self):
        data = self.__class__.objects.filter_by(id=self.id)._one()

        #noinspection PyUnresolvedReferences
        for field in self.__class__._fields.values():
            if field.db_field in data:
                self._data[field.name] = field.to_python(data[field.db_field])

    @classmethod
    def drop_collection(cls):
        cls.objects._collection.drop()


class EmbeddedDocument(BaseDocument):
    _meta = {'embedded': True}
