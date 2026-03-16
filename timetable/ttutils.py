from elisa import settings



#can you sonnet make me a function that will generate this bitmask? perfect, can you make it variable?
class TTUtils:
    """
    Utility class for timetable operations
    """
    #_weeks = settings.WEEKS  # Class-level variable
    @classmethod
    @property
    def TTE_full_week_bitmask(cls):
        """
        Generate a bitmask for every week
        every week bitmask SHOULD be N ones binary number as settings.weeks variable specifies
        """
        return (1 << settings.WEEKS) - 1







