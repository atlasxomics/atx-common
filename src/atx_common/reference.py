import logging
from pathlib import Path
from typing import Dict, Optional

from latch.types import LatchFile


logging.basicConfig(
    format="%(levelname)s - %(asctime)s - %(message)s", level=logging.INFO
)


# ---------------------------------------------------------------------------
# DBiT channel-to-point-size mapping for spatial plots
# ---------------------------------------------------------------------------
pt_sizes: Dict[int, Dict[str, float]] = {
    50:  {"dim": 75,   "qc": 25},
    96:  {"dim": 10,   "qc": 5},
    210: {"dim": 0.25, "qc": 0.25},
    220: {"dim": 0.25, "qc": 0.25},
}


# ---------------------------------------------------------------------------
# Chromosome sizes
# ---------------------------------------------------------------------------
mm10_chrsizes = {
    "chr1": 195471971, "chr2": 182113224, "chr3": 160039680, "chr4": 156508116,
    "chr5": 151834684, "chr6": 149736546, "chr7": 145441459, "chr8": 129401213,
    "chr9": 124595110, "chr10": 130694993, "chr11": 122082543,
    "chr12": 120129022, "chr13": 120421639, "chr14": 124902244,
    "chr15": 104043685, "chr16": 98207768, "chr17": 94987271,
    "chr18": 90702639, "chr19": 61431566, "chrX": 171031299,
    "chrY": 91744698, "chrM": 16299,
}

hg38_chrsizes = {
    "chr1": 248956422, "chr2": 242193529, "chr3": 198295559, "chr4": 190214555,
    "chr5": 181538259, "chr6": 170805979, "chr7": 159345973, "chr8": 145138636,
    "chr9": 138394717, "chr10": 133797422, "chr11": 135086622,
    "chr12": 133275309, "chr13": 114364328, "chr14": 107043718,
    "chr15": 101991189, "chr16": 90338345, "chr17": 83257441,
    "chr18": 80373285, "chr19": 58617616, "chr20": 64444167, "chr21": 46709983,
    "chr22": 50818468, "chrX": 156040895, "chrY": 57227415, "chrM": 16569,
}

rnor6_chrsizes = {
    "chr1": 282763074, "chr2": 266435125, "chr4": 184226339, "chr3": 177699992,
    "chr5": 173707219, "chrX": 159970021, "chr6": 147991367, "chr7": 145729302,
    "chr8": 133307652, "chr9": 122095297, "chr14": 115493446, "chr13": 114033958,
    "chr10": 112626471, "chr15": 111246239, "chr17": 90843779, "chr16": 90668790,
    "chr11": 90463843, "chr18": 88201929, "chr19": 62275575, "chr20": 56205956,
    "chr12": 52716770, "chrY": 3310458, "chrM": 16313,
}

rn8_chrsizes = {
    "chr1": 270518180, "chr2": 251712708, "chr3": 189428310, "chr4": 184426481,
    "chr5": 172190305, "chr6": 147156653, "chr7": 137014596, "chr8": 132782436,
    "chr9": 121768150, "chr10": 107713808, "chr11": 99753367, "chr12": 52308831,
    "chr13": 109350286, "chr14": 109089856, "chr15": 108192169, "chr16": 91442908,
    "chr17": 93515804, "chr18": 86134022, "chr19": 74246245, "chr20": 56021148,
    "chrX": 157758123, "chrY": 59846084, "chrM": 16300,
}

chrsizes = {
    "mm10": mm10_chrsizes,
    "hg38": hg38_chrsizes,
    "rnor6": rnor6_chrsizes,
    "rn8": rn8_chrsizes,
}

# ---------------------------------------------------------------------------
# Reference annotations (GFF3 paths expected inside containers)
# ---------------------------------------------------------------------------
ref_dict = {
    "mm10": [mm10_chrsizes, "/root/references/gencode_vM25_GRCm38.gff3.gz"],
    "hg38": [hg38_chrsizes, "/root/references/gencode_v41_GRCh38.gff3.gz"],
    "rnor6": [rnor6_chrsizes, "/root/references/rn6_liftoff_mm10_RefSeq.gff3.gz"],
    "rn8": [rn8_chrsizes, "/root/references/rn8_ensembl116.gff3.gz"],
}

# ---------------------------------------------------------------------------
# Gene-key prefixes for QC filtering (mitochondrial / ribosomal)
# ---------------------------------------------------------------------------
gene_keys = {
    "mitochondrial": {
        "hg38": "MT-",
        "mm10": ("Mt-", "mt-"),
        "mm39": ("Mt-", "mt-"),
        "rnor6": ("Mt-", "mt-"),
        # Ensembl 116 names rat mito genes AY172581.*, except one unnamed Mt_rRNA.
        "rn8": ("AY172581.", "ENSRNOG00000081248", "Mt-", "mt-"),
    },
    "ribosomal": {
        "hg38": ("RPS", "RPL"),
        "mm10": ("Rps", "Rpl"),
        "mm39": ("Rps", "Rpl"),
        "rnor6": ("Rps", "Rpl"),
        "rn8": ("Rps", "Rpl"),
    },
}

# ---------------------------------------------------------------------------
# Genome FASTA / blacklist helpers
# ---------------------------------------------------------------------------
_fasta_paths = {
    "mm10": "s3://latch-public/test-data/13502/GRCm38_genome.fa",
    "hg38": "s3://latch-public/test-data/13502/GRCh38_genome.fa",
    "rnor6": "s3://latch-public/test-data/13502/Rnor6_genome.fa",
}

_blacklist_files = {
    "mm10": "mm10-blacklist.v2.bed",
    "hg38": "hg38-blacklist.v2.bed",
    "rnor6": "rn6_liftOver_mm10-blacklist.v2.bed",
    "rn8": "rn8_liftOver_mm10-blacklist.v2.bed",
}


def get_genome_fasta(genome: str) -> LatchFile:
    """Return a LatchFile for the reference genome FASTA on S3."""
    return LatchFile(_fasta_paths[genome])


def get_blacklist_path(genome: str) -> Optional[str]:
    """Resolve a genome-specific blacklist BED file from well-known directories.

    Returns the local path if found, or ``None`` (with a warning) otherwise.
    """
    try:
        filename = _blacklist_files[genome]
    except KeyError:
        logging.warning(
            "No blacklist mapping configured for genome '%s'; continuing "
            "without blacklist filtering.",
            genome,
        )
        return None

    search_dirs = [
        Path("/root/blacklist"),
        Path("/root/blacklists"),
        Path("blacklist"),
        Path("blacklists"),
    ]

    for base in search_dirs:
        candidate = base / filename
        if candidate.exists():
            return str(candidate)

    searched = ", ".join(str(d) for d in search_dirs)
    logging.warning(
        "Blacklist file '%s' not found (searched: %s); continuing without "
        "blacklist filtering.",
        filename,
        searched,
    )
    return None
