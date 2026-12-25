"""ComplaintIQ."""
import warnings

# pandas 2.3 triggers this harmless notice on numpy 2.5. Remove after moving to pandas 3.
warnings.filterwarnings("ignore", message="The 'generic' unit for NumPy timedelta")
