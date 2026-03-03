import pnt.ClubMember
from dataclasses import dataclass

@dataclass
class HackerClubMember(pnt.ClubMember):
    all_handles: ClassVar[set[str]]= field(default_factory=set)
    handle: str=''

    def __post_init__(self):
        cls = self.__class__
        if self.handle == '':
            self.handle = self.name.split()[0]
        if self.handle in self.all_handles:
            raise ValueError(f"Hadle '{self.handle}' already exists.")
        self.all_hadnles.add(self.hadle)

