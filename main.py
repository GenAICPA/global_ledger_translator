import argparse
import sys
from converters import (
    convert_saft_to_xbrl_gl,
    convert_iso21377_to_xbrl_gl,
    convert_aicpa_ads_to_xbrl_gl
)

def main():
    parser = argparse.ArgumentParser(description='Convert various audit data formats to XBRL GL.')
    parser.add_argument('input_file', help='The path to the input file.')
    parser.add_argument('output_file', help='The path to the output XBRL GL file.')
    parser.add_argument('format', choices=['saft', 'iso21377', 'aicpa_ads'], help='The format of the input file.')
    parser.add_argument('--table-type', help='The table type for AICPA ADS format (e.g., GL_Detail).')

    args = parser.parse_args()

    if args.format == 'saft':
        convert_saft_to_xbrl_gl(args.input_file, args.output_file)
    elif args.format == 'iso21377':
        # Note: This requires the schemas to be extracted first.
        # This script does not handle the extraction.
        convert_iso21377_to_xbrl_gl(args.input_file, args.output_file)
    elif args.format == 'aicpa_ads':
        if not args.table_type:
            print("Error: --table-type is required for AICPA ADS format.")
            sys.exit(1)
        convert_aicpa_ads_to_xbrl_gl(args.input_file, args.output_file, args.table_type)

if __name__ == '__main__':
    main()
