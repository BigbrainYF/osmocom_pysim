from uttlv import TLV

class FIX_TLV(TLV):
	"""TLV parser/generator that is based on uttlv"""
	def __init__(self, tag_size=1, len_size=1):
		super().__init__()
		self.tag_size = tag_size
		self.len_size = len_size

	def get_items(self):
		return self._items

