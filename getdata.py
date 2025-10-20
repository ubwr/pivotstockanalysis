import yfinance as yf
import pandas as pd
import numpy as np
import ta
import time
from datetime import time as datetime_time
from datetime import datetime
import math
import plotdata
import discord
import asyncio
import io
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# List of tickers that trigger the full buy/sell signal
turtle_list = []
grail_list = []
adx_gapper_list = []

# List of tickers for our historical trend analysis
historical_big_day_list = []
historical_five_day_list = []

# List of tickers that trigger the pre buy/sell signal
turtle_pre_list = []
grail_pre_list = []
adx_gapper_pre_list = []

# List of signal tables to be sent in our discord channel
turtle_tables = {}
holy_grail_tables = {}
adx_gapper_tables = {}

# List of plots for mean averages
mean_plots = {}
five_day_trend_plots = {}

# This day in history plot list
this_day_in_history_plot = {}

# Tuple signal tracker list
signal_tracker = []

# Market cap tracker for big movers
big_movers_market_cap_sorter = {}

# Market cap tracker for long runners
runners_market_cap_sorter = {}

# Backup ticker list in case the Wikipedia list fails
sp500 = ['MMM', 'AOS', 'ABT', 'ABBV', 'ACN', 'ADBE', 'AMD', 'AES', 'AFL', 'A', 'APD', 'ABNB', 'AKAM', 'ALB', 'ARE', 'ALGN', 'ALLE', 'LNT', 'ALL', 'GOOGL', 'GOOG', 'MO', 'AMZN', 'AMCR', 'AEE', 'AAL', 'AEP', 'AXP', 'AIG', 'AMT', 'AWK', 'AMP', 'AME', 'AMGN', 'APH', 'ADI', 'ANSS', 'AON', 'APA', 'AAPL', 'AMAT', 'APTV', 'ACGL', 'ADM', 'ANET', 'AJG', 'AIZ', 'T', 'ATO', 'ADSK', 'ADP', 'AZO', 'AVB', 'AVY', 'AXON', 'BKR', 'BALL', 'BAC', 'BK', 'BBWI', 'BAX', 'BDX', 'BRK.B', 'BBY', 'BIO', 'TECH', 'BIIB', 'BLK', 'BX', 'BA', 'BKNG', 'BWA', 'BXP', 'BSX', 'BMY', 'AVGO', 'BR', 'BRO', 'BF.B', 'BLDR', 'BG', 'CDNS', 'CZR', 'CPT', 'CPB', 'COF', 'CAH', 'KMX', 'CCL', 'CARR', 'CTLT', 'CAT', 'CBOE', 'CBRE', 'CDW', 'CE', 'COR', 'CNC', 'CNP', 'CF', 'CHRW', 'CRL', 'SCHW', 'CHTR', 'CVX', 'CMG', 'CB', 'CHD', 'CI', 'CINF', 'CTAS', 'CSCO', 'C', 'CFG', 'CLX', 'CME', 'CMS', 'KO', 'CTSH', 'CL', 'CMCSA', 'CMA', 'CAG', 'COP', 'ED', 'STZ', 'CEG', 'COO', 'CPRT', 'GLW', 'CPAY', 'CTVA', 'CSGP', 'COST', 'CTRA', 'CCI', 'CSX', 'CMI', 'CVS', 'DHR', 'DRI', 'DVA', 'DAY', 'DECK', 'DE', 'DAL', 'DVN', 'DXCM', 'FANG', 'DLR', 'DFS', 'DG', 'DLTR', 'D', 'DPZ', 'DOV', 'DOW', 'DHI', 'DTE', 'DUK', 'DD', 'EMN', 'ETN', 'EBAY', 'ECL', 'EIX', 'EW', 'EA', 'ELV', 'LLY', 'EMR', 'ENPH', 'ETR', 'EOG', 'EPAM', 'EQT', 'EFX', 'EQIX', 'EQR', 'ESS', 'EL', 'ETSY', 'EG', 'EVRG', 'ES', 'EXC', 'EXPE', 'EXPD', 'EXR', 'XOM', 'FFIV', 'FDS', 'FICO', 'FAST', 'FRT', 'FDX', 'FIS', 'FITB', 'FSLR', 'FE', 'FI', 'FMC', 'F', 'FTNT', 'FTV', 'FOXA', 'FOX', 'BEN', 'FCX', 'GRMN', 'IT', 'GE', 'GEHC', 'GEV', 'GEN', 'GNRC', 'GD', 'GIS', 'GM', 'GPC', 'GILD', 'GPN', 'GL', 'GS', 'HAL', 'HIG', 'HAS', 'HCA', 'DOC', 'HSIC', 'HSY', 'HES', 'HPE', 'HLT', 'HOLX', 'HD', 'HON', 'HRL', 'HST', 'HWM', 'HPQ', 'HUBB', 'HUM', 'HBAN', 'HII', 'IBM', 'IEX', 'IDXX', 'ITW', 'ILMN', 'INCY', 'IR', 'PODD', 'INTC', 'ICE', 'IFF', 'IP', 'IPG', 'INTU', 'ISRG', 'IVZ', 'INVH', 'IQV', 'IRM', 'JBHT', 'JBL', 'JKHY', 'J', 'JNJ', 'JCI', 'JPM', 'JNPR', 'K', 'KVUE', 'KDP', 'KEY', 'KEYS', 'KMB', 'KIM', 'KMI', 'KLAC', 'KHC', 'KR', 'LHX', 'LH', 'LRCX', 'LW', 'LVS', 'LDOS', 'LEN', 'LIN', 'LYV', 'LKQ', 'LMT', 'L', 'LOW', 'LULU', 'LYB', 'MTB', 'MRO', 'MPC', 'MKTX', 'MAR', 'MMC', 'MLM', 'MAS', 'MA', 'MTCH', 'MKC', 'MCD', 'MCK', 'MDT', 'MRK', 'META', 'MET', 'MTD', 'MGM', 'MCHP', 'MU', 'MSFT', 'MAA', 'MRNA', 'MHK', 'MOH', 'TAP', 'MDLZ', 'MPWR', 'MNST', 'MCO', 'MS', 'MOS', 'MSI', 'MSCI', 'NDAQ', 'NTAP', 'NFLX', 'NEM', 'NWSA', 'NWS', 'NEE', 'NKE', 'NI', 'NDSN', 'NSC', 'NTRS', 'NOC', 'NCLH', 'NRG', 'NUE', 'NVDA', 'NVR', 'NXPI', 'ORLY', 'OXY', 'ODFL', 'OMC', 'ON', 'OKE', 'ORCL', 'OTIS', 'PCAR', 'PKG', 'PANW', 'PARA', 'PH', 'PAYX', 'PAYC', 'PYPL', 'PNR', 'PEP', 'PFE', 'PCG', 'PM', 'PSX', 'PNW', 'PNC', 'POOL', 'PPG', 'PPL', 'PFG', 'PG', 'PGR', 'PLD', 'PRU', 'PEG', 'PTC', 'PSA', 'PHM', 'QRVO', 'PWR', 'QCOM', 'DGX', 'RL', 'RJF', 'RTX', 'O', 'REG', 'REGN', 'RF', 'RSG', 'RMD', 'RVTY', 'RHI', 'ROK', 'ROL', 'ROP', 'ROST', 'RCL', 'SPGI', 'CRM', 'SBAC', 'SLB', 'STX', 'SRE', 'NOW', 'SHW', 'SPG', 'SWKS', 'SJM', 'SNA', 'SOLV', 'SO', 'LUV', 'SWK', 'SBUX', 'STT', 'STLD', 'STE', 'SYK', 'SMCI', 'SYF', 'SNPS', 'SYY', 'TMUS', 'TROW', 'TTWO', 'TPR', 'TRGP', 'TGT', 'TEL', 'TDY', 'TFX', 'TER', 'TSLA', 'TXN', 'TXT', 'TMO', 'TJX', 'TSCO', 'TT', 'TDG', 'TRV', 'TRMB', 'TFC', 'TYL', 'TSN', 'USB', 'UBER', 'UDR', 'ULTA', 'UNP', 'UAL', 'UPS', 'URI', 'UNH', 'UHS', 'VLO', 'VTR', 'VLTO', 'VRSN', 'VRSK', 'VZ', 'VRTX', 'VTRS', 'VICI', 'V', 'VST', 'VMC', 'WRB', 'GWW', 'WAB', 'WBA', 'WMT', 'DIS', 'WBD', 'WM', 'WAT', 'WEC', 'WFC', 'WELL', 'WST', 'WDC', 'WRK', 'WY', 'WMB', 'WTW', 'WYNN', 'XEL', 'XYL', 'YUM', 'ZBRA', 'ZBH', 'ZTS']

# List of major US indexes
indexes = ['^SPX', '^IXIC', '^DJI', '^RUT']

"""
try:
    # Scrape the list of S&P 500 companies from Wikipedia
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    tables = pd.read_html(url)

    # Extract the ticker symbols from the table
    sp500_table = tables[0]
    tickers = sp500_table['Symbol'].tolist()

    # If the ticker list from Wikipedia comes up empty, set it to our backup list
    if (tickers == None or len(tickers) == 0):
        tickers = sp500

except:
    tickers = sp500
"""

tickers = ['AADI', 'AAGR', 'AAGRW', 'AAL', 'AAME', 'AAOI', 'AAON', 'AAPL', 'ABAT', 'ABCL', 'ABEO', 'ABIO', 'ABL', 'ABLLL', 'ABLLW', 'ABNB', 'ABOS', 'ABSI', 'ABUS', 'ABVC', 'ABVE', 'ABVEW', 'ACAB', 'ACABU', 'ACABW', 'ACAC', 'ACACU', 'ACACW', 'ACAD', 'ACB', 'ACCD', 'ACDC', 'ACET', 'ACHC', 'ACHV', 'ACIC', 'ACIW', 'ACLS', 'ACLX', 'ACMR', 'ACNB', 'ACNT', 'ACON', 'ACONW', 'ACRS', 'ACRV', 'ACST', 'ACT', 'ACTG', 'ACTU', 'ACVA', 'ACXP', 'ADBE', 'ADD', 'ADEA', 'ADGM', 'ADI', 'ADIL', 'ADMA', 'ADN', 'ADNWW', 'ADP', 'ADPT', 'ADSK', 'ADTN', 'ADTX', 'ADUS', 'ADV', 'ADVM', 'ADVWW', 'AEAE', 'AEAEW', 'AEHR', 'AEI', 'AEIS', 'AEMD', 'AENT', 'AENTW', 'AEP', 'AERT', 'AERTW', 'AEYE', 'AFBI', 'AFCG', 'AFJK', 'AFJKU', 'AFRM', 'AGAE', 'AGEN', 'AGFY', 'AGIO', 'AGNC', 'AGNCL', 'AGNCM', 'AGNCN', 'AGNCO', 'AGNCP', 'AGRI', 'AGYS', 'AHCO', 'AIEV', 'AIFF', 'AILE', 'AILEW', 'AIMAU', 'AIMBU', 'AIMD', 'AIOT', 'AIP', 'AIRE', 'AIRG', 'AIRJ', 'AIRJW', 'AIRS', 'AIRT', 'AIRTP', 'AISP', 'AISPW', 'AITR', 'AITRU', 'AKAM', 'AKBA', 'AKRO', 'AKTS', 'AKYA', 'ALAB', 'ALBT', 'ALCE', 'ALCO', 'ALCY', 'ALCYU', 'ALCYW', 'ALDX', 'ALEC', 'ALF', 'ALFUU', 'ALFUW', 'ALGM', 'ALGN', 'ALGS', 'ALGT', 'ALHC', 'ALIM', 'ALKT', 'ALLK', 'ALLO', 'ALLR', 'ALMS', 'ALNT', 'ALNY', 'ALOT', 'ALPP', 'ALRM', 'ALRN', 'ALRS', 'ALSA', 'ALSAU', 'ALSAW', 'ALT', 'ALTI', 'ALTO', 'ALTR', 'ALTS', 'ALVR', 'ALXO', 'ALZN', 'AMAL', 'AMAT', 'AMBA', 'AMCX', 'AMD', 'AMED', 'AMGN', 'AMIX', 'AMKR', 'AMLI', 'AMLX', 'AMPG', 'AMPGW', 'AMPH', 'AMPL', 'AMRK', 'AMRX', 'AMSC', 'AMSF', 'AMST', 'AMSWA', 'AMTX', 'AMWD', 'AMZN', 'ANAB', 'ANDE', 'ANEB', 'ANGI', 'ANGO', 'ANIK', 'ANIP', 'ANIX', 'ANNX', 'ANSC', 'ANSCU', 'ANSCW', 'ANSS', 'ANTX', 'ANY', 'AOGO', 'AOGOW', 'AOUT', 'APA', 'APCX', 'APCXW', 'APDN', 'APEI', 'APGE', 'APLD', 'APLM', 'APLMW', 'APLS', 'APLT', 'APOG', 'APP', 'APPF', 'APPN', 'APPS', 'APRE', 'APTO', 'APVO', 'APXI', 'APYX', 'AQB', 'AQMS', 'AQST', 'AQU', 'ARAY', 'ARCB', 'ARCC', 'ARDX', 'AREB', 'AREBW', 'AREC', 'ARHS', 'ARKO', 'ARKOW', 'ARKR', 'ARLP', 'AROW', 'ARQ', 'ARQT', 'ARRY', 'ARTL', 'ARTNA', 'ARTV', 'ARTW', 'ARVN', 'ARWR', 'ASLE', 'ASMB', 'ASNS', 'ASO', 'ASPI', 'ASRT', 'ASRV', 'ASST', 'ASTC', 'ASTE', 'ASTH', 'ASTI', 'ASTL', 'ASTLW', 'ASTS', 'ASTSW', 'ASUR', 'ASYS', 'ATEC', 'ATER', 'ATEX', 'ATHA', 'ATLC', 'ATLCL', 'ATLCP', 'ATLCZ', 'ATLO', 'ATLX', 'ATMCR', 'ATMCW', 'ATMVR', 'ATNF', 'ATNFW', 'ATNI', 'ATOM', 'ATOS', 'ATRA', 'ATRC', 'ATRO', 'ATSG', 'ATXI', 'ATXS', 'ATYR', 'AUBN', 'AUGX', 'AUID', 'AUPH', 'AUR', 'AURA', 'AUROW', 'AUUD', 'AVAH', 'AVAV', 'AVBP', 'AVDX', 'AVGO', 'AVGR', 'AVIR', 'AVNW', 'AVO', 'AVPT', 'AVPTW', 'AVT', 'AVTE', 'AVTX', 'AVXL', 'AWH', 'AWRE', 'AXDX', 'AXGN', 'AXNX', 'AXON', 'AXSM', 'AXTI', 'AYRO', 'AYTU', 'AZ', 'AZPN', 'AZTA', 'BACK', 'BAER', 'BAERW', 'BAFN', 'BAND', 'BANF', 'BANFP', 'BANR', 'BANX', 'BASE', 'BATRA', 'BATRK', 'BAYA', 'BAYAU', 'BBCP', 'BBGI', 'BBIO', 'BBLG', 'BBLGW', 'BBSI', 'BCAB', 'BCAL', 'BCAN', 'BCBP', 'BCDA', 'BCG', 'BCGWW', 'BCLI', 'BCML', 'BCOV', 'BCOW', 'BCPC', 'BCRX', 'BCTX', 'BCTXW', 'BDSX', 'BDTX', 'BEAM', 'BEAT', 'BEATW', 'BECN', 'BEEM', 'BELFA', 'BELFB', 'BENF', 'BENFW', 'BFC', 'BFI', 'BFIIW', 'BFIN', 'BFRG', 'BFRGW', 'BFRI', 'BFRIW', 'BFST', 'BGC', 'BGFV', 'BGXX', 'BHAC', 'BHACU', 'BHF', 'BHFAL', 'BHFAM', 'BHFAN', 'BHFAO', 'BHFAP', 'BHIL', 'BHRB', 'BIAF', 'BIAFW', 'BIGC', 'BIIB', 'BIOR', 'BIRD', 'BITF', 'BIVI', 'BJDX', 'BJRI', 'BKHA', 'BKHAR', 'BKHAU', 'BKNG', 'BKR', 'BKYI', 'BL', 'BLAC', 'BLACR', 'BLACU', 'BLACW', 'BLBD', 'BLBX', 'BLDE', 'BLDEW', 'BLDP', 'BLEUR', 'BLFS', 'BLFY', 'BLIN', 'BLKB', 'BLMN', 'BLNK', 'BLTE', 'BLUE', 'BLZE', 'BMBL', 'BMEA', 'BMRA', 'BMRC', 'BMRN', 'BNAI', 'BNAIW',
            'BNGO', 'BNIX', 'BNIXR', 'BNIXW', 'BNOX', 'BNTC', 'BNZI', 'BOCN', 'BOCNU', 'BOF', 'BOKF', 'BOLD', 'BOLT', 'BOOM', 'BOTJ', 'BOWN', 'BOXL', 'BPMC', 'BPOP', 'BPOPM', 'BPRN', 'BPTH', 'BRAC', 'BRACR', 'BRAG', 'BRFH', 'BRID', 'BRKH', 'BRKHU', 'BRKHW', 'BRKL', 'BRKR', 'BRLT', 'BRTX', 'BRY', 'BRZE', 'BSBK', 'BSET', 'BSFC', 'BSLK', 'BSLKW', 'BSRR', 'BSVN', 'BSY', 'BTAI', 'BTBD', 'BTBDW', 'BTBT', 'BTCS', 'BTM', 'BTMD', 'BTMWW', 'BTOC', 'BTOG', 'BTSG', 'BTSGU', 'BUSE', 'BVFL', 'BVS', 'BWB', 'BWBBP', 'BWEN', 'BWFG', 'BWIN', 'BWMN', 'BYFC', 'BYND', 'BYRN', 'BYSI', 'BZFD', 'BZFDW', 'CABA', 'CAC', 'CACC', 'CADL', 'CAKE', 'CALC', 'CALM', 'CAPR', 'CAR', 'CARA', 'CARE', 'CARG', 'CARM', 'CART', 'CARV', 'CASH', 'CASI', 'CASS', 'CASY', 'CATY', 'CBAN', 'CBFV', 'CBNK', 'CBRG', 'CBRL', 'CBSH', 'CBUS', 'CCAP', 'CCB', 'CCBG', 'CCCC', 'CCCS', 'CCD', 'CCIX', 'CCIXU', 'CCIXW', 'CCLD', 'CCLDO', 'CCLDP', 'CCNE', 'CCNEP', 'CCOI', 'CCRN', 'CCSI', 'CCTS', 'CCTSU', 'CCTSW', 'CDAQ', 'CDAQU', 'CDAQW', 'CDIO', 'CDLX', 'CDMO', 'CDNA', 'CDNS', 'CDT', 'CDTTW', 'CDTX', 'CDW', 'CDXC', 'CDXS', 'CDZI', 'CDZIP', 'CEAD', 'CEADW', 'CECO', 'CEG', 'CELC', 'CELH', 'CELU', 'CELUW', 'CELZ', 'CENT', 'CENTA', 'CENX', 'CEP', 'CERO', 'CEROW', 'CERS', 'CERT', 'CETX', 'CETY', 'CEVA', 'CFB', 'CFBK', 'CFFI', 'CFFN', 'CFFS', 'CFFSU', 'CFLT', 'CFSB', 'CG', 'CGABL', 'CGBD', 'CGBDL', 'CGC', 'CGEM', 'CGNX', 'CGO', 'CGON', 'CGTX', 'CHCI', 'CHCO', 'CHDN', 'CHEF', 'CHI', 'CHK', 'CHKEL', 'CHKEW', 'CHKEZ', 'CHMG', 'CHRD', 'CHRS', 'CHRW', 'CHSCL', 'CHSCM', 'CHSCN', 'CHSCO', 'CHSCP', 'CHTR', 'CHUY', 'CHW', 'CHX', 'CHY', 'CIFR', 'CIFRW', 'CIGI', 'CINF', 'CING', 'CINGW', 'CISO', 'CITE', 'CITEU', 'CITEW', 'CIVB', 'CKPT', 'CLAR', 'CLBK', 'CLDX', 'CLFD', 'CLIR', 'CLMB', 'CLMT', 'CLNE', 'CLNN', 'CLNNW', 'CLOE', 'CLOER', 'CLOEU', 'CLOV', 'CLPT', 'CLRB', 'CLRO', 'CLSD', 'CLSK', 'CLST', 'CMAX', 'CMAXW', 'CMCO', 'CMCSA', 'CMCT', 'CME', 'CMLS', 'CMND', 'CMPO', 'CMPOW', 'CMPX', 'CMRX', 'CMTL', 'CNDT', 'CNFR', 'CNFRZ', 'CNOB', 'CNOBP', 'CNSL', 'CNSP', 'CNTM', 'CNTX', 'CNTY', 'CNVS', 'CNXC', 'CNXN', 'COCH', 'COCHW', 'COCO', 'COCP', 'CODA', 'CODX', 'COEP', 'COEPW', 'COFS', 'COGT', 'COHU', 'COIN', 'COKE', 'COLB', 'COLL', 'COLM', 'COMM', 'COO', 'COOP', 'CORT', 'CORZ', 'CORZW', 'CORZZ', 'COSM', 'COST', 'COYA', 'CPB', 'CPBI', 'CPHC', 'CPIX', 'CPRT', 'CPRX', 'CPSH', 'CPSS', 'CPTN', 'CPTNW', 'CPZ', 'CRAI', 'CRBP', 'CRBU', 'CRCT', 'CRDF', 'CRDL', 'CRDO', 'CREX', 'CRGX', 'CRIS', 'CRKN', 'CRMD', 'CRMT', 'CRNC', 'CRNX', 'CRON', 'CROX', 'CRSR', 'CRUS', 'CRVL', 'CRVO', 'CRVS', 'CRWD', 'CRWS', 'CSBR', 'CSCI', 'CSCO', 'CSGP', 'CSGS', 'CSIQ', 'CSLMW', 'CSLR', 'CSLRW', 'CSPI', 'CSQ', 'CSTL', 'CSWC', 'CSWCZ', 'CSWI', 'CSX', 'CTAS', 'CTBI', 'CTCX', 'CTHR', 'CTKB', 'CTLP', 'CTMX', 'CTNM', 'CTNT', 'CTOR', 'CTRN', 'CTSH', 'CTSO', 'CTXR', 'CUB', 'CUBA', 'CUBWU', 'CUBWW', 'CUE', 'CURI', 'CURIW', 'CUTR', 'CVBF', 'CVCO', 'CVGI', 'CVGW', 'CVKD', 'CVLT', 'CVRX', 'CVV', 'CWBC', 'CWD', 'CWST', 'CXAI', 'CXAIW', 'CXDO', 'CYCC', 'CYCCP', 'CYCN', 'CYN', 'CYRX', 'CYTH', 'CYTHW', 'CYTK', 'CZFS', 'CZNC', 'CZR', 'CZWI', 'DAIO', 'DAKT', 'DALN', 'DARE', 'DASH', 'DATS', 'DATSW', 'DAVE', 'DAVEW', 'DAWN', 'DBGI', 'DBGIW', 'DBX', 'DCBO', 'DCGO', 'DCOM', 'DCOMG', 'DCOMP', 'DCTH', 'DDOG', 'DECA', 'DENN', 'DERM', 'DFLI', 'DFLIW', 'DGHI', 'DGICA', 'DGICB', 'DGII', 'DGLY', 'DH', 'DHAI', 'DHAIW', 'DHC', 'DHCNI', 'DHCNL', 'DHIL', 'DIBS', 'DIOD', 'DJCO', 'DJT', 'DJTWW', 'DKNG', 'DLHC', 'DLPN', 'DLTH', 'DLTR', 'DMAC', 'DMLP', 'DMRC', 'DNLI', 'DNTH', 'DNUT', 'DOCU', 'DOMH', 'DOMO', 'DORM', 'DPCS', 'DPCSU', 'DPCSW', 'DPRO', 'DRCT', 'DRMA', 'DRMAW', 'DRRX', 'DRUG', 'DRVN', 'DSGN',
              'DSGR', 'DSGX', 'DSP', 'DTI', 'DTIL', 'DTSQU', 'DTST', 'DTSTW', 'DUOL', 'DUOT', 'DVAX', 'DWSN', 'DXCM', 'DXLG', 'DXPE', 'DXR', 'DXYN', 'DYAI', 'DYN', 'EA', 'EAST', 'EBAY', 'EBC', 'EBMT', 'EBTC', 'ECBK', 'ECDA', 'ECOR', 'ECPG', 'EDBL', 'EDBLW', 'EDIT', 'EDSA', 'EDUC', 'EEFT', 'EEIQ', 'EFOI', 'EFSC', 'EFSCP', 'EGAN', 'EGBN', 'EGHT', 'EGIO', 'EGRX', 'EHTH', 'EKSO', 'ELAB', 'ELBM', 'ELDN', 'ELEV', 'ELSE', 'ELTX', 'ELUT', 'ELVA', 'ELVN', 'ELYM', 'EMBC', 'EMCG', 'EMCGR', 'EMCGU', 'EMKR', 'EML', 'ENG', 'ENGN', 'ENGNW', 'ENPH', 'ENSC', 'ENSG', 'ENTA', 'ENTG', 'ENTO', 'ENVB', 'ENVX', 'EOLS', 'EOSE', 'EOSEW', 'EPIX', 'EPRX', 'EPSN', 'EQ', 'EQIX', 'ERAS', 'ERIE', 'ERII', 'ERNA', 'ESCA', 'ESHA', 'ESLA', 'ESLAW', 'ESOA', 'ESPR', 'ESQ', 'ESSA', 'ETHA', 'ETNB', 'ETON', 'ETSY', 'EU', 'EURKU', 'EVCM', 'EVER', 'EVGO', 'EVGOW', 'EVLV', 'EVLVW', 'EVOK', 'EVRG', 'EVTV', 'EWBC', 'EWCZ', 'EWTX', 'EXAS', 'EXC', 'EXEL', 'EXFY', 'EXLS', 'EXPE', 'EXPI', 'EXPO', 'EXTR', 'EYE', 'EYEN', 'EYPT', 'EZFL', 'EZPW', 'FA', 'FAAS', 'FAASW', 'FANG', 'FARM', 'FARO', 'FAST', 'FAT', 'FATBB', 'FATBP', 'FATBW', 'FATE', 'FBIO', 'FBIOP', 'FBIZ', 'FBLG', 'FBNC', 'FBRX', 'FBYD', 'FBYDW', 'FCAP', 'FCBC', 'FCCO', 'FCEL', 'FCFS', 'FCNCA', 'FCNCO', 'FCNCP', 'FCUV', 'FDBC', 'FDMT', 'FDSB', 'FDUS', 'FEAM', 'FEIM', 'FELE', 'FEMY', 'FENC', 'FFBC', 'FFIC', 'FFIE', 'FFIEW', 'FFIN', 'FFIV', 'FFNW', 'FGBI', 'FGBIP', 'FGEN', 'FGF', 'FGFPP', 'FGI', 'FGIWW', 'FHB', 'FHTX', 'FIAC', 'FIACW', 'FIBK', 'FINW', 'FIP', 'FISI', 'FITB', 'FITBI', 'FITBO', 'FITBP', 'FIVE', 'FIVN', 'FIZZ', 'FKWL', 'FLD', 'FLDDU', 'FLDDW', 'FLGC', 'FLGT', 'FLIC', 'FLL', 'FLNC', 'FLNT', 'FLUX', 'FLWS', 'FLXS', 'FLYE', 'FLYW', 'FMAO', 'FMBH', 'FMNB', 'FMST', 'FNGR', 'FNKO', 'FNLC', 'FNWB', 'FNWD', 'FOLD', 'FONR', 'FORA', 'FORD', 'FORL', 'FORM', 'FORR', 'FOSL', 'FOSLL', 'FOX', 'FOXA', 'FOXF', 'FPAY', 'FRAF', 'FRBA', 'FRGT', 'FRLA', 'FRLAW', 'FRME', 'FRMEP', 'FROG', 'FRPH', 'FRPT', 'FRSH', 'FRST', 'FRZA', 'FSBC', 'FSBW', 'FSEA', 'FSFG', 'FSHP', 'FSHPR', 'FSHPU', 'FSLR', 'FSTR', 'FSUN', 'FSV', 'FTAI', 'FTAIM', 'FTAIN', 'FTAIO', 'FTAIP', 'FTCI', 'FTDR', 'FTEK', 'FTHM', 'FTII', 'FTLF', 'FTNT', 'FTRE', 'FULC', 'FULT', 'FULTP', 'FUNC', 'FUND', 'FUSB', 'FVCB', 'FWONA', 'FWONK', 'FWRD', 'FWRG', 'FXNC', 'FYBR', 'GABC', 'GAIA', 'GAIN', 'GAINL', 'GAINN', 'GAINZ', 'GALT', 'GAME', 'GANX', 'GATE', 'GATEU', 'GBBK', 'GBBKW', 'GBDC', 'GBIO', 'GBNY', 'GCBC', 'GCMG', 'GCMGW', 'GDEN', 'GDRX', 'GDST', 'GDSTR', 'GDSTU', 'GDYN', 'GECC', 'GECCI', 'GECCM', 'GECCO', 'GECCZ', 'GEG', 'GEGGL', 'GEHC', 'GEN', 'GENK', 'GEOS', 'GERN', 'GEVO', 'GFS', 'GH', 'GHIX', 'GHIXU', 'GHSI', 'GIFI', 'GIGGU', 'GIII', 'GILD', 'GIPR', 'GIPRW', 'GLAD', 'GLADZ', 'GLBZ', 'GLDD', 'GLLI', 'GLLIR', 'GLLIU', 'GLLIW', 'GLPI', 'GLSI', 'GLST', 'GLSTR', 'GLUE', 'GLYC', 'GMGI', 'GNLN', 'GNLX', 'GNPX', 'GNSS', 'GNTX', 'GO', 'GOCO', 'GODN', 'GODNR', 'GOEV', 'GOEVW', 'GOGO', 'GOOD', 'GOODN', 'GOODO', 'GOOG', 'GOOGL', 'GORV', 'GOSS', 'GOVX', 'GOVXW', 'GP', 'GPAT', 'GPATW', 'GPCR', 'GPRE', 'GPRO', 'GRAL', 'GRDI', 'GRDIW', 'GREE', 'GREEL', 'GRI', 'GROW', 'GRPN', 'GRTS', 'GRWG', 'GRYP', 'GSBC', 'GSHD', 'GSIT', 'GT', 'GTAC', 'GTBP', 'GTHX', 'GTIM', 'GTLB', 'GUTS', 'GV', 'GVP', 'GWAV', 'GWRS', 'GXAI', 'GYRE', 'GYRO', 'HA', 'HAFC', 'HAIN', 'HALO', 'HAS', 'HAYN', 'HBAN', 'HBANL', 'HBANM', 'HBANP', 'HBCP', 'HBIO', 'HBNC', 'HBT', 'HCAT', 'HCKT', 'HCP', 'HCSG', 'HCTI', 'HCVI', 'HCVIW', 'HCWB', 'HDSN', 'HEAR', 'HEES', 'HEPA', 'HFBL', 'HFFG', 'HFWA', 'HGBL', 'HHS', 'HIFS', 'HITI', 'HIVE', 'HLIT', 'HLMN', 'HLNE', 'HLVX', 'HLXB', 'HMNF', 'HMST', 'HNNA', 'HNNAZ', 'HNRG', 'HNST', 'HNVR', 'HOFT', 'HOFV', 'HOFVW',
                'HOLO', 'HOLOW', 'HOLX', 'HON', 'HONDU', 'HONE', 'HOOD', 'HOOK', 'HOPE', 'HOTH', 'HOUR', 'HOVNP', 'HOVR', 'HOVRW', 'HOWL', 'HPCO', 'HPK', 'HPKEW', 'HQI', 'HQY', 'HRMY', 'HROW', 'HROWL', 'HROWM', 'HRTX', 'HRZN', 'HSCS', 'HSDT', 'HSIC', 'HSII', 'HSON', 'HSPO', 'HST', 'HSTM', 'HTBI', 'HTBK', 'HTIA', 'HTIBP', 'HTLD', 'HTLF', 'HTLFP', 'HTZ', 'HTZWW', 'HUBG', 'HUMA', 'HUMAW', 'HURC', 'HURN', 'HUT', 'HWBK', 'HWC', 'HWCPZ', 'HWH', 'HWKN', 'HYFM', 'HYMC', 'HYMCL', 'HYMCW', 'HYPR', 'HYZN', 'HYZNW', 'IAC', 'IART', 'IAS', 'IBAC', 'IBACR', 'IBCP', 'IBKR', 'IBOC', 'IBRX', 'IBTX', 'ICAD', 'ICCC', 'ICCH', 'ICCT', 'ICFI', 'ICHR', 'ICMB', 'ICU', 'ICUCW', 'ICUI', 'IDAI', 'IDCC', 'IDN', 'IDXX', 'IDYA', 'IEP', 'IESC', 'IGMS', 'IGTA', 'IGTAR', 'IGTAU', 'IHRT', 'III', 'IIIV', 'IKNA', 'IKT', 'ILMN', 'ILPT', 'IMCC', 'IMKTA', 'IMMR', 'IMMX', 'IMNM', 'IMNN', 'IMRX', 'IMUX', 'IMVT', 'IMXI', 'INAB', 'INAQ', 'INAQU', 'INAQW', 'INBK', 'INBKZ', 'INBS', 'INBX', 'INCY', 'INDB', 'INDI', 'INDP', 'INFN', 'INGN', 'INHD', 'INKT', 'INM', 'INMB', 'INNV', 'INO', 'INOD', 'INSE', 'INSG', 'INSM', 'INTA', 'INTC', 'INTE', 'INTEW', 'INTG', 'INTS', 'INTU', 'INTZ', 'INVA', 'INVE', 'INVO', 'INZY', 'IONS', 'IOSP', 'IOVA', 'IPA', 'IPAR', 'IPDN', 'IPGP', 'IPSC', 'IPW', 'IPWR', 'IPX', 'IPXX', 'IPXXU', 'IPXXW', 'IRAA', 'IRBT', 'IRDM', 'IRIX', 'IRMD', 'IROH', 'IROHR', 'IROHW', 'IRON', 'IROQ', 'IRTC', 'IRWD', 'ISPC', 'ISPO', 'ISPOW', 'ISPR', 'ISRG', 'ISRL', 'ISRLU', 'ISRLW', 'ISSC', 'ISTR', 'ITCI', 'ITI', 'ITIC', 'ITOS', 'ITRI', 'IVAC', 'IVCP', 'IVDA', 'IVDAW', 'IVP', 'IVVD', 'IZEA', 'JACK', 'JAGX', 'JAKK', 'JAMF', 'JANX', 'JBHT', 'JBLU', 'JBSS', 'JCTCF', 'JEWL', 'JJSF', 'JKHY', 'JMSB', 'JNVR', 'JOUT', 'JRSH', 'JSM', 'JSPR', 'JSPRW', 'JVA', 'JYNT', 'KA', 'KALA', 'KALU', 'KAVL', 'KDLY', 'KDLYW', 'KDP', 'KE', 'KELYA', 'KELYB', 'KEQU', 'KFFB', 'KGEI', 'KHC', 'KIDS', 'KINS', 'KIRK', 'KITT', 'KITTW', 'KLAC', 'KLTR', 'KLXE', 'KNSA', 'KOD', 'KOPN', 'KOSS', 'KPLT', 'KPLTW', 'KPRX', 'KPTI', 'KRMD', 'KRNY', 'KRON', 'KROS', 'KRRO', 'KRT', 'KRUS', 'KRYS', 'KSCP', 'KTCC', 'KTOS', 'KTRA', 'KTTA', 'KTTAW', 'KURA', 'KVAC', 'KVHI', 'KWE', 'KWESW', 'KYMR', 'KYTX', 'KZR', 'LAB', 'LAKE', 'LAMR', 'LANC', 'LAND', 'LANDM', 'LANDO', 'LANDP', 'LARK', 'LASE', 'LASR', 'LATG', 'LAUR', 'LAZR', 'LBPH', 'LBRDA', 'LBRDK', 'LBRDP', 'LCID', 'LCNB', 'LCUT', 'LCW', 'LDTC', 'LDTCW', 'LDWY', 'LE', 'LECO', 'LEE', 'LEGH', 'LEGN', 'LENZ', 'LESL', 'LEXX', 'LEXXW', 'LFCR', 'LFLY', 'LFLYW', 'LFMD', 'LFMDP', 'LFST', 'LFUS', 'LFVN', 'LGIH', 'LGMK', 'LGND', 'LGO', 'LGVN', 'LIDR', 'LIDRW', 'LIF', 'LIFW', 'LIFWW', 'LILA', 'LILAK', 'LIN', 'LINC', 'LIND', 'LINE', 'LINK', 'LION', 'LIPO', 'LITE', 'LITM', 'LIVE', 'LIXT', 'LIXTW', 'LKFN', 'LKQ', 'LLYVA', 'LLYVK', 'LMAT', 'LMB', 'LMFA', 'LMNR', 'LNKB', 'LNSR', 'LNT', 'LNTH', 'LNW', 'LNZA', 'LNZAW', 'LOAN', 'LOCO', 'LOGC', 'LOGI', 'LOOP', 'LOPE', 'LOVE', 'LPAAU', 'LPCN', 'LPLA', 'LPRO', 'LPSN', 'LPTH', 'LPTX', 'LQDA', 'LQDT', 'LQR', 'LRCX', 'LRFC', 'LRHC', 'LRMR', 'LSBK', 'LSCC', 'LSEA', 'LSEAW', 'LSH', 'LSTA', 'LSTR', 'LSXMA', 'LSXMB', 'LSXMK', 'LTBR', 'LTRN', 'LTRX', 'LTRY', 'LTRYW', 'LUCD', 'LUCY', 'LUCYW', 'LULU', 'LUMO', 'LUNA', 'LUNG', 'LUNR', 'LUNRW', 'LUXH', 'LUXHP', 'LVLU', 'LVO', 'LWAY', 'LWLG', 'LXEO', 'LXRX', 'LYEL', 'LYFT', 'LYRA', 'LYTS', 'LZ', 'MACI', 'MACIU', 'MACIW', 'MAMA', 'MAMO', 'MANH', 'MAPS', 'MAPSW', 'MAR', 'MARA', 'MARPS', 'MARX', 'MARXR', 'MASI', 'MASS', 'MAT', 'MATW', 'MAYS', 'MBAVU', 'MBCN', 'MBIN', 'MBINM', 'MBINN', 'MBINO', 'MBIO', 'MBNKP', 'MBRX', 'MBUU', 'MBWM', 'MCAA', 'MCAAW', 'MCAG', 'MCAGR', 'MCAGU', 'MCBS', 'MCFT', 'MCHP', 'MCHX', 'MCRB', 'MCRI', 'MCVT', 'MDAI', 'MDAIW',
                  'MDB', 'MDBH', 'MDGL', 'MDIA', 'MDLZ', 'MDRR', 'MDRRP', 'MDXG', 'ME', 'MEDP', 'MEDS', 'MEIP', 'MEOH', 'MERC', 'MESA', 'META', 'METC', 'METCB', 'METCL', 'MFIC', 'MFICL', 'MFIN', 'MGEE', 'MGNI', 'MGNX', 'MGOL', 'MGPI', 'MGRC', 'MGRM', 'MGRX', 'MGTX', 'MGX', 'MGYR', 'MICS', 'MIDD', 'MIND', 'MINDP', 'MIRA', 'MIRM', 'MIST', 'MITA', 'MITAU', 'MITAW', 'MITK', 'MKSI', 'MKTW', 'MKTX', 'MLAB', 'MLGO', 'MLKN', 'MLTX', 'MLYS', 'MMLP', 'MMSI', 'MNKD', 'MNMD', 'MNOV', 'MNPR', 'MNRO', 'MNSB', 'MNSBP', 'MNST', 'MNTK', 'MNTS', 'MNTSW', 'MNTX', 'MOBX', 'MODD', 'MODV', 'MOFG', 'MOGO', 'MOND', 'MORN', 'MOVE', 'MPAA', 'MPB', 'MPWR', 'MQ', 'MRAM', 'MRBK', 'MRCC', 'MRCY', 'MRIN', 'MRKR', 'MRNA', 'MRNO', 'MRNOW', 'MRNS', 'MRSN', 'MRTN', 'MRVI', 'MRVL', 'MSAI', 'MSBI', 'MSBIP', 'MSEX', 'MSFT', 'MSGM', 'MSS', 'MSSA', 'MSSAR', 'MSSAW', 'MSTR', 'MTCH', 'MTEM', 'MTEX', 'MTRX', 'MTSI', 'MTTR', 'MU', 'MULN', 'MVBF', 'MVIS', 'MVST', 'MVSTW', 'MXCT', 'MXL', 'MYFW', 'MYGN', 'MYPS', 'MYPSW', 'MYRG', 'NAII', 'NAOV', 'NARI', 'NATH', 'NATR', 'NAUT', 'NAVI', 'NB', 'NBBK', 'NBIX', 'NBN', 'NBST', 'NBSTW', 'NBTB', 'NCMI', 'NCNO', 'NCPL', 'NCPLW', 'NCSM', 'NDAQ', 'NDLS', 'NDRA', 'NDSN', 'NECB', 'NEO', 'NEOG', 'NEOV', 'NEOVW', 'NEPH', 'NERV', 'NETD', 'NETDW', 'NEWT', 'NEWTG', 'NEWTI', 'NEWTZ', 'NEXT', 'NFBK', 'NFE', 'NFLX', 'NGNE', 'NHTC', 'NICK', 'NIOBW', 'NKGN', 'NKLA', 'NKSH', 'NKTR', 'NKTX', 'NMFC', 'NMFCZ', 'NMHI', 'NMHIW', 'NMIH', 'NMRA', 'NMRK', 'NMTC', 'NN', 'NNAG', 'NNAGR', 'NNAGU', 'NNAGW', 'NNAVW', 'NNBR', 'NNE', 'NODK', 'NOTV', 'NOVT', 'NPAB', 'NPABU', 'NPCE', 'NRBO', 'NRC', 'NRDS', 'NRIM', 'NRIX', 'NRXP', 'NRXPW', 'NSIT', 'NSSC', 'NSTS', 'NSYS', 'NTAP', 'NTBL', 'NTCT', 'NTGR', 'NTIC', 'NTLA', 'NTNX', 'NTRA', 'NTRB', 'NTRBW', 'NTRP', 'NTRS', 'NTRSO', 'NTWK', 'NURO', 'NUTX', 'NUVL', 'NUWE', 'NUZE', 'NVAC', 'NVACR', 'NVAX', 'NVCT', 'NVDA', 'NVEC', 'NVEE', 'NVEI', 'NVFY', 'NVNO', 'NVOS', 'NVTS', 'NWBI', 'NWE', 'NWFL', 'NWL', 'NWPX', 'NWS', 'NWSA', 'NXGL', 'NXGLW', 'NXL', 'NXLIW', 'NXPL', 'NXPLW', 'NXST', 'NXT', 'NXTC', 'NXU', 'NYMT', 'NYMTI', 'NYMTL', 'NYMTM', 'NYMTN', 'NYMTZ', 'OABI', 'OABIW', 'OAKU', 'OB', 'OBIO', 'OBLG', 'OBT', 'OCC', 'OCCI', 'OCCIN', 'OCCIO', 'OCEA', 'OCEAW', 'OCFC', 'OCFCP', 'OCGN', 'OCSL', 'OCTO', 'OCUL', 'OCUP', 'OCX', 'ODFL', 'ODP', 'ODVWZ', 'OESX', 'OFLX', 'OFS', 'OFSSH', 'OGI', 'OKTA', 'OLB', 'OLED', 'OLLI', 'OLMA', 'OLPX', 'OM', 'OMAB', 'OMCL', 'OMER', 'OMEX', 'OMGA', 'OMIC', 'ON', 'ONB', 'ONBPO', 'ONBPP', 'ONCO', 'ONCT', 'ONCY', 'ONDS', 'ONEW', 'ONFO', 'ONFOW', 'ONVO', 'ONYX', 'OPAL', 'OPBK', 'OPCH', 'OPEN', 'OPHC', 'OPI', 'OPINL', 'OPK', 'OPOF', 'OPRT', 'OPRX', 'OPTN', 'OPTX', 'OPTXW', 'OPXS', 'ORGN', 'ORGNW', 'ORGO', 'ORGS', 'ORIC', 'ORLY', 'ORRF', 'OS', 'OSBC', 'OSIS', 'OSPN', 'OSS', 'OSUR', 'OTEX', 'OTLK', 'OTRK', 'OTTR', 'OVBC', 'OVID', 'OVLY', 'OXLC', 'OXLCI', 'OXLCL', 'OXLCN', 'OXLCO', 'OXLCP', 'OXLCZ', 'OXSQ', 'OXSQG', 'OXSQZ', 'OZK', 'OZKAP', 'PAA', 'PACB', 'PAGP', 'PAHC', 'PAL', 'PALI', 'PALT', 'PANL', 'PANW', 'PARA', 'PARAA', 'PASG', 'PATK', 'PAVM', 'PAYO', 'PAYOW', 'PAYS', 'PAYX', 'PBBK', 'PBFS', 'PBHC', 'PBM', 'PBMWW', 'PBPB', 'PBYI', 'PCAR', 'PCB', 'PCH', 'PCRX', 'PCSA', 'PCSC', 'PCT', 'PCTTU', 'PCTTW', 'PCTY', 'PCVX', 'PCYO', 'PDCO', 'PDEX', 'PDFS', 'PDLB', 'PDSB', 'PDYN', 'PDYNW', 'PEBK', 'PEBO', 'PECO', 'PEGA', 'PEGY', 'PENN', 'PEP', 'PEPG', 'PESI', 'PET', 'PETQ', 'PETS', 'PETWW', 'PEV', 'PFBC', 'PFC', 'PFG', 'PFIE', 'PFIS', 'PFMT', 'PFTA', 'PFTAU', 'PFX', 'PFXNZ', 'PGC', 'PGEN', 'PGNY', 'PHAT', 'PHIO', 'PI', 'PIII', 'PIK', 'PINC', 'PIRS', 'PIXY', 'PKBK', 'PKOH', 'PLAB', 'PLAY', 'PLBC', 'PLBY', 'PLCE', 'PLL', 'PLMI', 'PLMJ', 'PLMJW',
                    'PLMR', 'PLPC', 'PLRX', 'PLSE', 'PLUG', 'PLUS', 'PLXS', 'PMCB', 'PMD', 'PMN', 'PMTS', 'PMVP', 'PNBK', 'PNFP', 'PNFPP', 'PNRG', 'PNTG', 'POAI', 'POCI', 'PODC', 'PODD', 'POET', 'POLA', 'POOL', 'POWI', 'POWL', 'POWW', 'POWWP', 'PPBI', 'PPC', 'PPIH', 'PPSI', 'PPTA', 'PPYA', 'PPYAU', 'PRAA', 'PRAX', 'PRCH', 'PRCT', 'PRDO', 'PRFT', 'PRGS', 'PRLD', 'PRLH', 'PRLHU', 'PRLHW', 'PRME', 'PROF', 'PROK', 'PROP', 'PROV', 'PRPH', 'PRPL', 'PRPO', 'PRSO', 'PRTA', 'PRTC', 'PRTG', 'PRTH', 'PRTS', 'PRVA', 'PSEC', 'PSMT', 'PSNL', 'PSTV', 'PSTX', 'PTC', 'PTCT', 'PTEN', 'PTGX', 'PTIX', 'PTIXW', 'PTLO', 'PTMN', 'PTON', 'PTPI', 'PTSI', 'PTVE', 'PTWO', 'PTWOU', 'PTWOW', 'PUBM', 'PULM', 'PVBC', 'PWOD', 'PWP', 'PWUP', 'PWUPW', 'PXLW', 'PYCR', 'PYPL', 'PYXS', 'PZZA', 'QCOM', 'QCRH', 'QDEL', 'QETA', 'QETAR', 'QIPT', 'QLGN', 'QLYS', 'QMCO', 'QNCX', 'QNST', 'QNTM', 'QOMO', 'QQQX', 'QRHC', 'QRTEA', 'QRTEB', 'QRTEP', 'QRVO', 'QSI', 'QSIAW', 'QTI', 'QTRX', 'QTTB', 'QUBT', 'QUIK', 'QXO', 'RAIL', 'RAND', 'RANI', 'RAPP', 'RAPT', 'RARE', 'RAVE', 'RBB', 'RBBN', 'RBCAA', 'RBKB', 'RCAT', 'RCEL', 'RCKT', 'RCKTW', 'RCKY', 'RCM', 'RCMT', 'RCRT', 'RDFN', 'RDI', 'RDIB', 'RDNT', 'RDUS', 'RDVT', 'RDZN', 'RDZNW', 'REAL', 'REAX', 'REBN', 'REFI', 'REFR', 'REG', 'REGCO', 'REGCP', 'REGN', 'REKR', 'RELI', 'RELIW', 'RELL', 'RELY', 'RENB', 'RENE', 'RENEW', 'RENT', 'REPL', 'REVB', 'REVBW', 'REYN', 'RFIL', 'RGCO', 'RGEN', 'RGF', 'RGLD', 'RGLS', 'RGNX', 'RGP', 'RGS', 'RGTI', 'RGTIW', 'RICK', 'RIGL', 'RILY', 'RILYG', 'RILYK', 'RILYL', 'RILYM', 'RILYN', 'RILYP', 'RILYT', 'RILYZ', 'RIOT', 'RIVN', 'RKDA', 'RKLB', 'RLAY', 'RLMD', 'RLYB', 'RMBI', 'RMBL', 'RMBS', 'RMCF', 'RMCO', 'RMCOW', 'RMNI', 'RMR', 'RMTI', 'RNA', 'RNAC', 'RNAZ', 'RNXT', 'ROAD', 'ROCK', 'ROCL', 'ROCLU', 'ROCLW', 'ROIC', 'ROKU', 'ROOT', 'ROP', 'ROST', 'RPAY', 'RPD', 'RPHM', 'RPID', 'RPRX', 'RPTX', 'RR', 'RRBI', 'RRGB', 'RRR', 'RSLS', 'RSSS', 'RSTN', 'RSVR', 'RSVRW', 'RUM', 'RUMBW', 'RUN', 'RUSHA', 'RUSHB', 'RVMD', 'RVMDW', 'RVNC', 'RVPH', 'RVPHW', 'RVSB', 'RVYL', 'RWAY', 'RWAYL', 'RWAYZ', 'RXRX', 'RXST', 'RXT', 'RYTM', 'RZLT', 'SABR', 'SABS', 'SABSW', 'SAFT', 'SAGE', 'SAIA', 'SAIC', 'SAMG', 'SANA', 'SANG', 'SANM', 'SANW', 'SASR', 'SATS', 'SAVA', 'SBAC', 'SBCF', 'SBFG', 'SBFM', 'SBFMW', 'SBGI', 'SBRA', 'SBSI', 'SBT', 'SBUX', 'SCHL', 'SCKT', 'SCLX', 'SCLXW', 'SCOR', 'SCPH', 'SCSC', 'SCVL', 'SCWO', 'SCWX', 'SCYX', 'SDGR', 'SDIG', 'SDOT', 'SDST', 'SDSTW', 'SEAT', 'SEATW', 'SEEL', 'SEER', 'SEIC', 'SELF', 'SENEA', 'SENEB', 'SERA', 'SERV', 'SEVN', 'SEZL', 'SFBC', 'SFIX', 'SFM', 'SFNC', 'SFST', 'SGA', 'SGBX', 'SGC', 'SGD', 'SGH', 'SGHT', 'SGLY', 'SGMA', 'SGML', 'SGMO', 'SGMT', 'SGRP', 'SGRY', 'SHBI', 'SHC', 'SHCR', 'SHCRW', 'SHEN', 'SHFS', 'SHFSW', 'SHIM', 'SHLS', 'SHOO', 'SHOT', 'SHOTW', 'SHPH', 'SHYF', 'SIBN', 'SIDU', 'SIEB', 'SIGA', 'SIGI', 'SIGIP', 'SILK', 'SILO', 'SIMA', 'SIMAU', 'SIMAW', 'SINT', 'SIRI', 'SITM', 'SKGR', 'SKGRU', 'SKGRW', 'SKIN', 'SKWD', 'SKYE', 'SKYT', 'SKYW', 'SKYX', 'SLAB', 'SLDB', 'SLDP', 'SLDPW', 'SLE', 'SLM', 'SLMBP', 'SLNG', 'SLNH', 'SLNHP', 'SLNO', 'SLP', 'SLRC', 'SLRN', 'SLRX', 'SLS', 'SMBC', 'SMCI', 'SMFL', 'SMID', 'SMLR', 'SMMT', 'SMPL', 'SMSI', 'SMTC', 'SMTI', 'SMXT', 'SNAL', 'SNAX', 'SNAXW', 'SNBR', 'SNCR', 'SNCRL', 'SNCY', 'SND', 'SNDL', 'SNDX', 'SNES', 'SNEX', 'SNFCA', 'SNGX', 'SNOA', 'SNPS', 'SNPX', 'SNSE', 'SNTI', 'SOBR', 'SOFI', 'SOHO', 'SOHOB', 'SOHON', 'SOHOO', 'SOND', 'SONDW', 'SONM', 'SONN', 'SONO', 'SOPA', 'SOTK', 'SOUN', 'SOUNW', 'SOWG', 'SPAI', 'SPFI', 'SPGC', 'SPKL', 'SPOK', 'SPRB', 'SPRO', 'SPRY', 'SPSC', 'SPT', 'SPTN', 'SPWH', 'SQFT', 'SQFTP', 'SQFTW', 'SRBK', 'SRCE', 'SRCL', 'SRDX', 'SRM', 'SRPT', 'SRRK',
                      'SRTS', 'SRZN', 'SSBI', 'SSBK', 'SSIC', 'SSKN', 'SSNC', 'SSP', 'SSRM', 'SSSS', 'SSSSL', 'SSTI', 'SSYS', 'STAA', 'STAF', 'STBA', 'STCN', 'STEP', 'STER', 'STGW', 'STHO', 'STI', 'STIM', 'STKL', 'STKS', 'STLD', 'STOK', 'STRA', 'STRL', 'STRM', 'STRO', 'STRR', 'STRRP', 'STRS', 'STRT', 'STSS', 'STSSW', 'STTK', 'SUNS', 'SUPN', 'SURG', 'SURGW', 'SUUN', 'SVC', 'SVCO', 'SVII', 'SVIIR', 'SVIIW', 'SVRA', 'SWAG', 'SWBI', 'SWIM', 'SWKH', 'SWKHL', 'SWKS', 'SWTX', 'SXTP', 'SXTPW', 'SYBT', 'SYBX', 'SYM', 'SYNA', 'SYPR', 'SYRA', 'SYRE', 'SYRS', 'SYTA', 'SYTAW', 'TACT', 'TAIT', 'TALK', 'TALKW', 'TARA', 'TARS', 'TASK', 'TAYD', 'TBBK', 'TBIO', 'TBLD', 'TBMC', 'TBMCR', 'TBNK', 'TBRG', 'TCBI', 'TCBIO', 'TCBK', 'TCBS', 'TCBX', 'TCMD', 'TCPC', 'TCRT', 'TCRX', 'TCX', 'TDUP', 'TECH', 'TECTP', 'TECX', 'TELA', 'TELO', 'TEM', 'TENB', 'TENX', 'TER', 'TERN', 'TFFP', 'TFIN', 'TFINP', 'TFSL', 'TGL', 'TGTX', 'TH', 'THAR', 'THCP', 'THFF', 'THRD', 'THRM', 'THRY', 'THTX', 'TIL', 'TILE', 'TIPT', 'TITN', 'TIVC', 'TKNO', 'TLF', 'TLIS', 'TLN', 'TLPH', 'TLRY', 'TLS', 'TLSI', 'TMC', 'TMCI', 'TMCWW', 'TMDX', 'TMTC', 'TMUS', 'TNDM', 'TNFA', 'TNGX', 'TNON', 'TNXP', 'TNYA', 'TOI', 'TOIIW', 'TOMZ', 'TOWN', 'TPCS', 'TPG', 'TPGXL', 'TPIC', 'TPST', 'TRAW', 'TRDA', 'TREE', 'TRIN', 'TRINI', 'TRINL', 'TRINZ', 'TRIP', 'TRMB', 'TRMK', 'TRML', 'TRNR', 'TRNS', 'TROW', 'TRS', 'TRST', 'TRUE', 'TRUG', 'TRUP', 'TRVI', 'TRVN', 'TSAT', 'TSBK', 'TSBX', 'TSCO', 'TSHA', 'TSLA', 'TSVT', 'TTD', 'TTEC', 'TTEK', 'TTGT', 'TTMI', 'TTNP', 'TTOO', 'TTSH', 'TTWO', 'TURN', 'TUSK', 'TVGN', 'TVGNW', 'TVTX', 'TW', 'TWFG', 'TWIN', 'TWKS', 'TWST', 'TXG', 'TXMD', 'TXN', 'TXRH', 'TYGO', 'TYRA', 'TZOO', 'UAL', 'UBCP', 'UBFO', 'UBSI', 'UBX', 'UCTT', 'UDMY', 'UEIC', 'UFCS', 'UFPI', 'UFPT', 'UG', 'UGRO', 'UHG', 'UHGWW', 'UK', 'UKOMW', 'ULBI', 'ULCC', 'ULH', 'ULTA', 'ULY', 'UMBF', 'UNB', 'UNCY', 'UNIT', 'UNTY', 'UONE', 'UONEK', 'UPBD', 'UPLD', 'UPST', 'UPWK', 'UPXI', 'URBN', 'UROY', 'USAP', 'USAU', 'USCB', 'USEG', 'USGO', 'USGOW', 'USIO', 'USLM', 'UTHR', 'UTMD', 'UVSP', 'VABK', 'VACHU', 'VALU', 'VANI', 'VBFC', 'VBNK', 'VBTX', 'VC', 'VCEL', 'VCNX', 'VCSA', 'VCTR', 'VCYT', 'VECO', 'VEEE', 'VERA', 'VERB', 'VERI', 'VERO', 'VERU', 'VERV', 'VERX', 'VEV', 'VFF', 'VGAS', 'VIASP', 'VIAV', 'VICR', 'VIGL', 'VINC', 'VINO', 'VIR', 'VIRC', 'VIRI', 'VIRT', 'VIRX', 'VISL', 'VITL', 'VIVK', 'VKTX', 'VLCN', 'VLGEA', 'VLY', 'VLYPN', 'VLYPO', 'VLYPP', 'VMAR', 'VMCA', 'VMD', 'VMEO', 'VNDA', 'VNOM', 'VOR', 'VOXR', 'VOXX', 'VRA', 'VRAR', 'VRCA', 'VRDN', 'VREX', 'VRM', 'VRME', 'VRMEW', 'VRNS', 'VRNT', 'VRPX', 'VRRM', 'VRSK', 'VRSN', 'VRTX', 'VS', 'VSAC', 'VSAT', 'VSEC', 'VSEE', 'VSEEW', 'VSSYW', 'VSTM', 'VTGN', 'VTNR', 'VTRS', 'VTSI', 'VTVT', 'VTYX', 'VUZI', 'VVOS', 'VXRT', 'VYGR', 'VYNE', 'WABC', 'WAFD', 'WAFDP', 'WALD', 'WALDW', 'WASH', 'WATT', 'WAVS', 'WAY', 'WBA', 'WBD', 'WBTN', 'WDAY', 'WDC', 'WDFC', 'WEN', 'WENA', 'WENAW', 'WERN', 'WEST', 'WESTW', 'WEYS', 'WFCF', 'WFRD', 'WGS', 'WGSWW', 'WHF', 'WHFCL', 'WHLM', 'WHLR', 'WHLRD', 'WHLRL', 'WHLRP', 'WINA', 'WING', 'WINT', 'WINVU', 'WISA', 'WKHS', 'WKSP', 'WLDN', 'WLFC', 'WMG', 'WMPN', 'WNEB', 'WOOF', 'WORX', 'WPRT', 'WRAP', 'WRLD', 'WSBC', 'WSBCP', 'WSBF', 'WSC', 'WSFS', 'WTBA', 'WTFC', 'WTFCM', 'WTFCP', 'WTMA', 'WTMAR', 'WULF', 'WVVI', 'WVVIP', 'WW', 'WWD', 'WYNN', 'XAIR', 'XBIO', 'XBIT', 'XBP', 'XBPEW', 'XCUR', 'XEL', 'XELA', 'XELAP', 'XELB', 'XENE', 'XERS', 'XFIN', 'XFINW', 'XFOR', 'XGN', 'XLO', 'XMTR', 'XNCR', 'XOMA', 'XOMAO', 'XOMAP', 'XOS', 'XOSWW', 'XPEL', 'XPON', 'XRAY', 'XRTX', 'XRX', 'XTIA', 'XWEL', 'XXII', 'YHGJ', 'YMAB', 'YORW', 'YOSH', 'YOTA', 'YYAI', 'Z', 'ZBRA', 'ZCAR', 'ZCARW', 'ZD', 'ZEO', 'ZEUS', 'ZG', 'ZI', 'ZIMV', 'ZION', 'ZIONL', 'ZIONO', 'ZIONP', 'ZM', 'ZNTL', 'ZPTA', 'ZPTAW', 'ZS', 'ZTEK', 'ZUMZ', 'ZVRA', 'ZVSA', 'ZYME', 'ZYXI']

"""
Turtle Soup Strategy
FOR BUYS (SELLS ARE REVERSED)
Today must make a new 20-day low-the lower the better.
The previous 20-day low must have occurred at least four trading sessions earlier. This is very important.
After the market falls below the prior 20-day low, place an entry buy stop 5-10 ticks above the previous 20-day low. This buy stop is good for today only.
If the buy stop is filled, immediately place an initial good-till cancelled sell stoploss one tick under today's low.
As the position becomes profitable, use a trailing stop to prevent giving back profits. Some of these trades will last two to three hours and some will last a few days. Due to the volatility and the noise at these 20-day high and low points, each market behaves differently.
Re-entry Rule: If you are stopped out on either day one or day two of the trade, you may re-enter on a buy Stop at your original entry price level (day one and day two only). By doing this, you should increase your profitability by a small amount.
"""

### Only run this during market hours
# Action is 'Buy' or 'Sell', previous is 'Low' or 'High'
# 'Buy' must always be with 'Low' and 'Sell' must always be with 'High'
def turtle_soup():
    turtle_tables = {}
    for ticker in tickers:
        try:
            if (ticker not in turtle_list):
                # Put the last 20 days of data for a given stock into a dataframe
                stock = yf.Ticker(ticker)
                info = stock.info
                hist = stock.history(period="6mo")

                # Make sure yfinance data is consistent
                previous_close = hist['Close'].iloc[-2]
                if not math.isclose(previous_close, stock.info['previousClose'], rel_tol=0.001):
                    continue

                # Track intraday data to get accurate open price
                intraday = stock.history(period="1d", interval="1m")
                latest_intraday_open = intraday['Open'].iloc[0]
                hist.loc[hist.index[-1], 'Open'] = latest_intraday_open

                today = hist.index[-1].strftime('%Y-%m-%d')

                if ticker == tickers[0] and today != today_date:
                    return

                # Calculate the 14ADX
                hist['ADX'] = ta.trend.adx(hist['High'], hist['Low'], hist['Close'], window=14, fillna=True)

                # Lets only look at Turtle Soup if its not contradicting a very strong trend.
                adx_over_thirty = hist['ADX'].iloc[-1] > 30 and hist['ADX'].iloc[-2] > 30
                if adx_over_thirty:
                    continue

                # exclude penny stocks, recent IPOs, and micro caps. 
                if hist['Close'].iloc[-1] < 1:
                    continue
                if int((stock.history(period="max")).index[0].strftime('%Y')) > 2021:
                    continue
                if float(info['marketCap']) < 150000000:
                    continue

                # Calculate MACD (12, 26, 9)
                macd = ta.trend.MACD(hist['Close'], window_slow=26, window_fast=12, window_sign=9)
                hist['MACD'] = macd.macd()
                hist['MACD_signal'] = macd.macd_signal()
                # Calculate 14 RSI
                hist['14RSI'] = ta.momentum.RSIIndicator(hist['Close'], window=14).rsi()

                hist = hist.tail(20)

                # For each stock, we have to do both a buy and sell check
                cont = False
                for index in range(2):
                    if index == 0:
                        action = 'Buy'
                        previous = 'Low'
                    else:
                        action = 'Sell'
                        previous = 'High'

                    # Sort dataframe by daily Lows/Highs
                    if action == 'Buy':
                        df_sorted = hist.sort_values(by=previous, ascending=False)
                    else:
                        df_sorted = hist.sort_values(by=previous, ascending=True)

                    df_sorted.reset_index(inplace=True)
                    df_sorted['Date'] = df_sorted['Date'].dt.tz_localize(None)

                    # Get the date of the last row (highest index) in the sorted DataFrame
                    highest_index_date = df_sorted['Date'].iloc[-1]
                    most_recent_date = df_sorted['Date'].max()

                    # Compare the dates
                    is_most_recent_date = highest_index_date == most_recent_date

                    # Get the dates of the highest two index dates
                    highest_index_dates = df_sorted['Date'].iloc[[-1, -2]]
                    date_start = np.datetime64(highest_index_dates.iloc[1], 'D')
                    date_end = np.datetime64(highest_index_dates.iloc[0], 'D')

                    # Calculate the number of trading days between the two dates
                    date_diff = np.busday_count(date_start, date_end)

                    if (is_most_recent_date and date_diff >= 4):
                        if round(df_sorted[previous].iloc[-1], 2) == round(df_sorted[previous].iloc[-2], 2):
                            cont = True
                        break

                if cont == True:
                    continue

                # We only want to do the calculations if the date that this signal triggers on is the most recent date
                # We also need to make sure its been at least 4 trading days since the previous low/high (as per the strategy)
                if (is_most_recent_date and date_diff >= 4):
                    new_df = df_sorted.tail(2)
                    hist_tail = hist.tail(4)
                    dates = hist_tail.index.date.tolist()
                    dates = [date.strftime('%Y-%m-%d') for date in dates]
                    previous_twenty_day = new_df['Date'].iloc[-2].strftime('%Y-%m-%d')
                    if previous_twenty_day in dates:
                        continue

                    # We need to make sure our if statement is checking the appropriate buy or sell scenario.
                    # The only way to do this is to see which action we are trying to check, and then populating our bool value with that information
                    diff_check = action == 'Buy'
                    diff_check_bool = False
                    if diff_check:
                                            # Check if we actually met the criteria to buy the stock
                        diff_check_bool = float(hist['Close'].iloc[-1]) > (float(new_df[previous].iloc[-2]) + 0.10)
                    else:
                                            # Check if we actually met the criteria to sell the stock
                        diff_check_bool = float(hist['Close'].iloc[-1]) < (float(new_df[previous].iloc[-2]) - 0.10)
                    
                    # 5 day price change
                    five_days_ago_close = hist['Close'].iloc[-6]
                    current_price = float(hist['Close'].iloc[-1])
                    if current_price > five_days_ago_close:
                        difference = f"+{round(float(((current_price - five_days_ago_close)/five_days_ago_close)*100), 2):,.2f}%"
                    elif current_price < five_days_ago_close:
                        difference = f"-{round(float(((five_days_ago_close - current_price)/five_days_ago_close)*100), 2):,.2f}%"
                    else:
                        difference = "0.00%"

                    if diff_check_bool or (ticker not in turtle_pre_list and ticker not in turtle_list):
                        # Some of the financial data may not be available in the dictionary
                        try:
                            data_table = [
                                ["Ticker", ticker],
                                ["Today's Date", f"{today}"],
                                [f"Today's {previous}", f"${round(new_df[previous].iloc[-1], 2):,.2f}"],
                                ["Current Price", f"${float(hist['Close'].iloc[-1]):,.2f}"],
                                [f"Previous 20 Day {previous}", f"${round(new_df[previous].iloc[-2], 2):,.2f}"],
                                [f"Previous 20 Day {previous} Date", f"{np.datetime64(new_df['Date'].iloc[-2], 'D')}"],
                                ["14ADX", f"{round(hist['ADX'].iloc[-1], 2):,.2f}"],
                                ["MACD(12,26,9)", f"{round(hist['MACD'].iloc[-1], 2):,.2f}"],
                                ["MACD Signal", f"{round(hist['MACD_signal'].iloc[-1], 2):,.2f}"],
                                ["14RSI", f"{round(hist['14RSI'].iloc[-1], 2):,.2f}"],
                                ["Industry", f"{info['industry']}"],
                                [f"Short %", f"{(float(info['shortPercentOfFloat'])*100):,.2f}%"],
                                ["5 Day Price Change", f"{difference}"]
                            ]
                        except:
                            data_table = [
                                ["Ticker", ticker],
                                ["Today's Date", f"{today}"],
                                [f"Today's {previous}", f"${round(new_df[previous].iloc[-1], 2):,.2f}"],
                                ["Current Price", f"${float(hist['Close'].iloc[-1]):,.2f}"],
                                [f"Previous 20 Day {previous}", f"${round(new_df[previous].iloc[-2], 2):,.2f}"],
                                [f"Previous 20 Day {previous} Date", f"{np.datetime64(new_df['Date'].iloc[-2], 'D')}"],
                                ["14ADX", f"{round(hist['ADX'].iloc[-1], 2):,.2f}"],
                                ["MACD(12,26,9)", f"{round(hist['MACD'].iloc[-1], 2):,.2f}"],
                                ["MACD Signal", f"{round(hist['MACD_signal'].iloc[-1], 2):,.2f}"],
                                ["14RSI", f"{round(hist['14RSI'].iloc[-1], 2):,.2f}"],
                                ["5 Day Price Change", f"{difference}"]
                            ]

                    if diff_check_bool:
                        title = f"Turtle Soup {action} Signal Criteria Met"
                        signal = plotdata.draw_signal_data_table(data_table, title)
                        turtle_tables[ticker] = signal
                        turtle_list.append(ticker)
                        signal_tracker.append((ticker, action, round(float(hist['Close'].iloc[-1]), 2), today, 'TS'))
                    """
                    elif (ticker not in turtle_pre_list and ticker not in turtle_list):
                        title = f"Turtle Soup Pre {action} Signal Criteria Met"
                        signal = plotdata.draw_signal_data_table(data_table, title)
                        turtle_tables[ticker] = signal
                        turtle_pre_list.append(ticker)
                    """
        # Kill the program if we intentionally Ctrl+C it. Otherwise let it continue
        except KeyboardInterrupt:
            print('KeyboardInterrupt detected. Shutting down...')
            return turtle_tables
        except Exception as e:
            print(f"{ticker} has thrown exception {e}")
            continue
    return turtle_tables

"""
The Holy Grail
FOR BUYS (SELLS ARE REVERSED)
A 14-period ADX must initially be greater than 30 and rising. This will identify a strongly trending market.
Look for a retracement in price to the 20-period exponential moving average. Usually the price retracement will be accompanied by a turndown in the ADX
When the price touches the 20-period exponential moving average, put a buy stop above the high of the previous bar.
Once filled, enter a protective sell stop at the newly formed swing low. Trail the stop as profits accrue and look to exit at the most recent swing high. If you think the market may continue its move, you might exit part of the position at the most recent swing high and tighten stops on the balance
If stopped out, re-enter this trade by placing a new buy stop at the original entry price.
After a successful trade, the ADX must once again turn up above 30 before another retracement to the moving average can be traded.
"""

# Action is 'Buy' or 'Sell', previous is 'Low' or 'High'
# 'Buy' must always be with 'High' and 'Sell' must always be with 'Low'
def holy_grail():
    holy_grail_tables = {}
    for ticker in tickers:
        try:
            if (ticker not in grail_list):
                # Get a 6 month dataframe of a stocks price action, and remove the most recent date
                data = yf.Ticker(ticker)
                info = data.info
                hist = data.history(period="6mo")

                # Make sure yfinance data is consistent
                previous_close = hist['Close'].iloc[-2]
                if not math.isclose(previous_close, data.info['previousClose'], rel_tol=0.001):
                    continue

                # Track intraday data to get accurate open price
                intraday = data.history(period="1d", interval="1m")
                latest_intraday_open = intraday['Open'].iloc[0]
                hist.loc[hist.index[-1], 'Open'] = latest_intraday_open

                today = hist.index[-1].strftime('%Y-%m-%d')

                if ticker == tickers[0] and today != today_date:
                    return
                
                # exclude penny stocks, recent IPOs, and micro caps. 
                if hist['Close'].iloc[-1] < 1:
                    continue
                if int((data.history(period="max")).index[0].strftime('%Y')) > 2021:
                    continue
                if float(info['marketCap']) < 150000000:
                    continue
                
                data = hist
                
                # Calculate MACD (12, 26, 9)
                macd = ta.trend.MACD(data['Close'], window_slow=26, window_fast=12, window_sign=9)
                data['MACD'] = macd.macd()
                data['MACD_signal'] = macd.macd_signal()
                # Calculate 14 RSI
                data['14RSI'] = ta.momentum.RSIIndicator(data['Close'], window=14).rsi()

                # Calculate the 14ADX and 20EMA for the current ticker
                data['ADX'] = ta.trend.adx(data['High'], data['Low'], data['Close'], window=14, fillna=True)
                data['20EMA'] = ta.trend.ema_indicator(data['Close'], window=20, fillna=True)

                                # Calculate 14-period +DI and -DI
                di_indicator_14 = ta.trend.ADXIndicator(high=data['High'], low=data['Low'], close=data['Close'], window=14)
                data['+DI'] = di_indicator_14.adx_pos()
                data['-DI'] = di_indicator_14.adx_neg()

                if data['+DI'].iloc[-2] > data['-DI'].iloc[-2]:
                    action = 'Buy'
                    previous = 'High'
                    # this is the case because if we only check close to yesterdays high, then we may miss the time when we hit that signal
                    live_action = data['High'].iloc[-1] > data['High'].iloc[-2]
                elif data['+DI'].iloc[-2] < data['-DI'].iloc[-2]:
                    action = 'Sell'
                    previous = 'Low'
                    live_action = data['Low'].iloc[-1] < data['Low'].iloc[-2]  
                else:
                    continue

                # This is to track if the price did hit the 20EMA via an overnight gap. 
                def gap_ema_helper(prev, cur):
                    if prev['20EMA'] > prev['High'] and cur['20EMA'] < cur['Low']:
                        return True
                    elif prev['Low'] > prev['20EMA'] and cur['High'] < cur['20EMA']:
                        return True
                    else:
                        return False

                data = data.tail(40)

                adx_over_thirty = data['ADX'].iloc[-1] > 30 and data['ADX'].iloc[-2] > 30

                if not adx_over_thirty:
                    continue
                                                        # see if price touched 20EMA
                gapped = gap_ema_helper(data.iloc[-2], data.iloc[-1])
                diff_check_bool = gapped or (adx_over_thirty and (data['20EMA'].iloc[-1] < data['High'].iloc[-1] and data['20EMA'].iloc[-1] > data['Low'].iloc[-1]))

                # 5 day price change
                five_days_ago_close = hist['Close'].iloc[-6]
                current_price = data['Close'].iloc[-1]
                if current_price > five_days_ago_close:
                    difference = f"+{round(float(((current_price - five_days_ago_close)/five_days_ago_close)*100), 2):,.2f}%"
                elif current_price < five_days_ago_close:
                    difference = f"-{round(float(((five_days_ago_close - current_price)/five_days_ago_close)*100), 2):,.2f}%"
                else:
                    difference = "0.00%"
                # Some of the financial data may not be available in the dictionary
                try:
                    data_table = [
                        ["Ticker", ticker],
                        ["Today's Date", f"{today}"],
                        [f"Previous {previous}", f"${round(data[previous].iloc[-2], 2):,.2f}"],
                        ["Current Price", f"${round(data['Close'].iloc[-1], 2):,.2f}"],
                        ["20EMA", f"{round(data['20EMA'].iloc[-1], 2):,.2f}"],
                        ["14ADX", f"{round(data['ADX'].iloc[-1], 2):,.2f}"],
                        ["MACD(12,26,9)", f"{round(hist['MACD'].iloc[-1], 2):,.2f}"],
                        ["MACD Signal", f"{round(hist['MACD_signal'].iloc[-1], 2):,.2f}"],
                        ["14RSI", f"{round(data['14RSI'].iloc[-1], 2):,.2f}"],
                        ["Industry", f"{info['industry']}"],
                        [f"Short %", f"{(float(info['shortPercentOfFloat'])*100):,.2f}%"],
                        ["5 Day Price Change", f"{difference}"]
                    ]
                except:
                    data_table = [
                        ["Ticker", ticker],
                        ["Today's Date", f"{today}"],
                        [f"Previous {previous}", f"${round(data[previous].iloc[-2], 2):,.2f}"],
                        ["Current Price", f"${round(data['Close'].iloc[-1], 2):,.2f}"],
                        ["20EMA", f"{round(data['20EMA'].iloc[-1], 2):,.2f}"],
                        ["14ADX", f"{round(data['ADX'].iloc[-1], 2):,.2f}"],
                        ["MACD(12,26,9)", f"{round(hist['MACD'].iloc[-1], 2):,.2f}"],
                        ["MACD Signal", f"{round(hist['MACD_signal'].iloc[-1], 2):,.2f}"],
                        ["14RSI", f"{round(data['14RSI'].iloc[-1], 2):,.2f}"],
                        ["5 Day Price Change", f"{difference}"]
                    ]

                i = 0
                live_action = False
                ema_count = 0
                cont = False

                # Check and see if we are already in a retracement and have hit a buy or sell from a few days ago.
                for index, row in data.tail(7).iterrows():
                    if i-1 >= 0:
                        is_a_gap = gap_ema_helper(previous_row, row)
                        if row['20EMA'] > row['Low'] and row['20EMA'] < row['High'] or is_a_gap:
                            ema_count += 1
                            if ema_count == 1:
                                if row['ADX'] > 30 and previous_row['ADX'] > 30:
                                    if previous_row['+DI'] > previous_row['-DI']:
                                        action = 'Buy'
                                        previous = 'High'
                                        live_action = data['Close'].iloc[-1] > previous_row['High']
                                        first_hit = live_action and data['High'].iloc[-2] < previous_row['High']
                                        pr = previous_row
                                        row_date = index.strftime('%Y-%m-%d')
                                    elif previous_row['+DI'] < previous_row['-DI']:
                                        action = 'Sell'
                                        previous = 'Low'
                                        live_action = data['Close'].iloc[-1] < previous_row['Low']
                                        first_hit = live_action and data['Low'].iloc[-2] > previous_row['Low']
                                        pr = previous_row
                                        row_date = index.strftime('%Y-%m-%d')
                                if previous_row['20EMA'] > previous_row['Low'] and previous_row['20EMA'] < previous_row['High'] and i == 1:
                                    cont = True
                                    break
                    previous_row = row
                    i += 1 
                
                if cont == True:
                    continue

                if live_action and ema_count < 4 and adx_over_thirty and first_hit:
                    print(f"Retracement hit for {ticker} {today}")
                    retracement_rows = data.tail(7).iterrows()
                    i = 0
                    em = 0
                    p = 0
                    date = 0
                    for index, row in retracement_rows:
                        if i-1 >= 0:
                            is_a_gap = gap_ema_helper(prior_row, row)
                            if row['20EMA'] > row['Low'] and row['20EMA'] < row['High'] or is_a_gap:
                                em += 1
                                if em == 1:
                                    if row['ADX'] > 30 and prior_row['ADX'] > 30:
                                        rt_row = prior_row
                                        if rt_row['+DI'] > rt_row['-DI']:
                                            p = 'High'
                                        elif rt_row['+DI'] < rt_row['-DI']:
                                            p = 'Low'
                            if p != 0:
                                if p == 'High':
                                    if row['High'] > rt_row['High']:
                                        date = index.strftime('%Y-%m-%d')
                                elif p == 'Low':
                                    if row['Low'] < rt_row['Low']:
                                        date = index.strftime('%Y-%m-%d')
                                if date != 0 and date != today:
                                    first_hit = False
                                    print (f"{ticker} price exceeded retracement high or low, but it wasn't the first time {date}.")
                                    break
                        prior_row = row
                        i += 1

                    if ticker not in grail_list and first_hit:
                        data_table[2] = [f"Retracement Previous {previous}", f"${round(pr[previous], 2):,.2f}"]
                        prev_date = ["Retracement Date", row_date]
                        data_table.insert(2, prev_date)
                        addition = [f"Today's {previous}", f"${round(data[previous].iloc[-1], 2):,.2f}"]
                        data_table.insert(3, addition)
                        title = f"Holy Grail {action} Signal Criteria Met"
                        signal = plotdata.draw_signal_data_table(data_table, title)
                        holy_grail_tables[ticker] = signal
                        grail_list.append(ticker)
                        signal_tracker.append((ticker, action, round(float(data['Close'].iloc[-1]), 2), today, 'HG'))
                        continue

                if diff_check_bool:
                    ema_count = 0
                    i = 0
                    # Check and see if today is the first day out of the last 10 that we've hit the 20EMA. If it is, then we are at the first day of retracement.
                    for index, row in data.tail(10).iterrows():
                        if i-1 >= 0:
                            is_a_gap = gap_ema_helper(previous_row, row)
                            if row['20EMA'] > row['Low'] and row['20EMA'] < row['High'] or is_a_gap:
                                ema_count += 1
                        previous_row = row
                        i += 1
                    if ema_count > 1:
                        continue

                    # Act                       
                    if live_action:
                        if ticker not in grail_list:
                            addition = [f"Today's {previous}", f"${round(data[previous].iloc[-1], 2):,.2f}"]
                            data_table.insert(3, addition)
                            title = f"Holy Grail {action} Signal Criteria Met"
                            signal = plotdata.draw_signal_data_table(data_table, title)
                            holy_grail_tables[ticker] = signal
                            grail_list.append(ticker)
                            signal_tracker.append((ticker, action, round(float(data['Close'].iloc[-1]), 2), today, 'HG'))
                    # Pre Act
                    """
                    else:
                        if ticker not in grail_pre_list and ticker not in grail_list:
                            title = f"Holy Grail Pre {action} Signal Criteria Met"
                            signal = plotdata.draw_signal_data_table(data_table, title)
                            holy_grail_tables[ticker] = signal
                            grail_pre_list.append(ticker)
                    """
        # Kill the program if we intentionally Ctrl+C it. Otherwise let it continue
        except KeyboardInterrupt:
            print('KeyboardInterrupt detected. Shutting down...')
            return holy_grail_tables
        except Exception as e:
            print(f"{ticker} has thrown exception {e}")
            continue
    return holy_grail_tables

"""
Here are the rules for this strategy:
1. We will use a `12-period ADX and a 28-period +DI/-DI. (Night sessions are omitted.)
2. The ADX must be greater than 30.
3. For buys, the +DI must be greater than the -DI; for sells, the -DI must be greater than the +DI

FOR BUYS (SELLS ARE REVERSED)
    1. Today's open must gap below yesterday's low.
    2. A buy stop is placed in the area of yesterday's low.
    3. If filled, a protective sell stop is placed at today's low.
    4. Lock in profits with a trailing stop and either exit the position before the close or carry it into the following day if it closes strongly.
"""
def adx_gapper():
    adx_gapper_tables = {}
    for ticker in tickers:
        try:
            if (ticker not in adx_gapper_list):
                # Get a 6 month dataframe of a stocks price action, and remove the most recent date
                data = yf.Ticker(ticker)
                info = data.info
                hist = data.history(period="6mo")

                # Make sure yfinance data is consistent
                previous_close = hist['Close'].iloc[-2]
                if not math.isclose(previous_close, data.info['previousClose'], rel_tol=0.001):
                    continue

                # Track intraday data to get accurate open price
                intraday = data.history(period="1d", interval="1m")
                latest_intraday_open = intraday['Open'].iloc[0]
                hist.loc[hist.index[-1], 'Open'] = latest_intraday_open

                today = hist.index[-1].strftime('%Y-%m-%d')        

                if ticker == tickers[0]:
                    global today_check
                    today_check = hist.index[-1].strftime('%Y-%m-%d')
                    if today != today_date:
                        return

                # exclude penny stocks, recent IPOs, and micro caps. 
                if hist['Close'].iloc[-1] < 1:
                    continue
                if int((data.history(period="max")).index[0].strftime('%Y')) > 2021:
                    continue
                if float(info['marketCap']) < 150000000:
                    continue

                data = hist

                # Calculate MACD (12, 26, 9)
                macd = ta.trend.MACD(data['Close'], window_slow=26, window_fast=12, window_sign=9)
                data['MACD'] = macd.macd()
                data['MACD_signal'] = macd.macd_signal()
                # Calculate 14 RSI
                data['14RSI'] = ta.momentum.RSIIndicator(data['Close'], window=14).rsi()

                # Calculate the 12ADX
                data['ADX'] = ta.trend.adx(data['High'], data['Low'], data['Close'], window=12, fillna=True)

                if data['ADX'].iloc[-1] < 30:
                    continue 

                # Calculate 28-period +DI and -DI
                di_indicator_28 = ta.trend.ADXIndicator(high=data['High'], low=data['Low'], close=data['Close'], window=28)
                data['+DI'] = di_indicator_28.adx_pos()
                data['-DI'] = di_indicator_28.adx_neg()

                # Todays' opening price must gap below previous days' low for buys
                buy = data['Open'].iloc[-1] < data['Low'].iloc[-2]
                    
                # Todays' opening price must gap above yesterdays' high for sells
                sell = data['Open'].iloc[-1] > data['High'].iloc[-2]

                if not buy and not sell:
                    continue

                else:
                    # For buys, the +DI must be greater than the -DI; for sells, the -DI must be greater than the +DI
                    if buy:
                        pre_signal_check = data['+DI'].iloc[-1] > data['-DI'].iloc[-1]
                    else:
                        pre_signal_check = data['-DI'].iloc[-1] > data['+DI'].iloc[-1]

                if not pre_signal_check:
                    continue

                # A buy stop is placed in the area of yesterday's low. A sell is placed in the area of yesterday's high.
                pre_string = 'Pre '
                official_signal = False
                if buy and pre_signal_check:
                    yesterday_string = 'Low'
                    if data['Close'].iloc[-1] > data['Low'].iloc[-2]:
                        pre_string = 'Buy'
                        official_signal = True
                    else:
                        pre_string += 'Buy'
                
                if sell and pre_signal_check:
                    yesterday_string = 'High'
                    if data['Close'].iloc[-1] < data['High'].iloc[-2]:
                        pre_string = 'Sell'
                        official_signal = True
                    else:
                        pre_string += 'Sell'
                
                # 5 day price change
                five_days_ago_close = hist['Close'].iloc[-6]
                current_price = data['Close'].iloc[-1]
                if current_price > five_days_ago_close:
                    difference = f"+{round(float(((current_price - five_days_ago_close)/five_days_ago_close)*100), 2):,.2f}%"
                elif current_price < five_days_ago_close:
                    difference = f"-{round(float(((five_days_ago_close - current_price)/five_days_ago_close)*100), 2):,.2f}%"
                else:
                    difference = "0.00%"
                # Some of the financial data may not be available in the dictionary
                try:
                    data_table = [
                        ["Ticker", ticker],
                        ["Today's Date", f"{today}"],
                        ["Today's Open", f"${round(data['Open'].iloc[-1], 2):,.2f}"],
                        [f"Previous {yesterday_string}", f"${round(data[yesterday_string].iloc[-2], 2):,.2f}"],
                        ["Current Price", f"${round(data['Close'].iloc[-1], 2):,.2f}"],
                        ["12ADX", f"{round(data['ADX'].iloc[-1], 2):,.2f}"],
                        ["28 +DI", f"{round(data['+DI'].iloc[-1], 2):,.2f}"],
                        ["28 -DI", f"{round(data['-DI'].iloc[-1], 2):,.2f}"],
                        ["MACD(12,26,9)", f"{round(hist['MACD'].iloc[-1], 2):,.2f}"],
                        ["MACD Signal", f"{round(hist['MACD_signal'].iloc[-1], 2):,.2f}"],
                        ["14RSI", f"{round(data['14RSI'].iloc[-1], 2):,.2f}"],
                        ["Industry", f"{info['industry']}"],
                        [f"Short %", f"{(float(info['shortPercentOfFloat'])*100):,.2f}%"],
                        ["5 Day Price Change", f"{difference}"]
                    ]
                except:
                    data_table = [
                        ["Ticker", ticker],
                        ["Today's Date", f"{today}"],
                        ["Today's Open", f"${round(data['Open'].iloc[-1], 2):,.2f}"],
                        [f"Previous {yesterday_string}", f"${round(data[yesterday_string].iloc[-2], 2):,.2f}"],
                        ["Current Price", f"${round(data['Close'].iloc[-1], 2):,.2f}"],
                        ["12ADX", f"{round(data['ADX'].iloc[-1], 2):,.2f}"],
                        ["28 +DI", f"{round(data['+DI'].iloc[-1], 2):,.2f}"],
                        ["28 -DI", f"{round(data['-DI'].iloc[-1], 2):,.2f}"],
                        ["MACD(12,26,9)", f"{round(hist['MACD'].iloc[-1], 2):,.2f}"],
                        ["MACD Signal", f"{round(hist['MACD_signal'].iloc[-1], 2):,.2f}"],
                        ["14RSI", f"{round(data['14RSI'].iloc[-1], 2):,.2f}"],
                        ["5 Day Price Change", f"{difference}"]
                    ]

                # Act                       
                if official_signal:
                    if ticker not in adx_gapper_list:
                        title = f"ADX Gapper {pre_string} Signal Criteria Met"
                        signal = plotdata.draw_signal_data_table(data_table, title)
                        adx_gapper_tables[ticker] = signal
                        adx_gapper_list.append(ticker)
                        signal_tracker.append((ticker, pre_string, round(float(data['Close'].iloc[-1]), 2), today, 'ADXG'))
                # Pre Act
                """
                else:
                    if ticker not in adx_gapper_pre_list and ticker not in adx_gapper_list:
                        title = f"ADX Gapper {pre_string} Signal Criteria Met"
                        signal = plotdata.draw_signal_data_table(data_table, title)
                        adx_gapper_tables[ticker] = signal
                        adx_gapper_pre_list.append(ticker)
                """
        # Kill the program if we intentionally Ctrl+C it. Otherwise let it continue
        except KeyboardInterrupt:
            print('KeyboardInterrupt detected. Shutting down...')
            return adx_gapper_tables
        except Exception as e:
            print(f"{ticker} has thrown exception {e}")
            continue
    return adx_gapper_tables

"""
for each stock, get their average green day move and average red day move
check if todays move is greater than 3 standard deviations from the mean based on if its green or red
if it is, then look in its history at every time previous that it had a move > 3 standard deviations from the mean. track what happens in the day, 5 day and 20 days out from that.
if its more than 10 occurances, add to list
"""
def mean_averages():
    mean_plots = {}
    for ticker in tickers:
        try:
            if ticker not in historical_big_day_list:
                data = yf.Ticker(ticker)
                # Get today's open and close
                intraday = data.history(period="1mo")
                intraday = intraday.tail(1)
                latest_intraday_close = intraday['Close'].iloc[-1]

                # Get our all time history for the stock, excluding today's data
                all_time_history = data.history(period="max")

                all_time_history = all_time_history.drop(all_time_history.tail(1).index)
                previous_close = all_time_history['Close'].iloc[-1]

                # Make sure yfinance data is consistent
                if not math.isclose(previous_close, data.info['previousClose'], rel_tol=0.001):
                    continue

                # exclude penny stocks, recent IPOs, and micro caps. 
                if all_time_history['Close'].iloc[-1] < 1:
                    continue
                if int((data.history(period="max")).index[0].strftime('%Y')) > 2021:
                    continue
                info = data.info
                if float(info['marketCap']) < 150000000:
                    continue

                # If today is a green day, this will be true. Otherwise it will be false
                green = latest_intraday_close > previous_close

                # Track all our daily percentages for green and red days
                running_total = {}

                # Check every row. If today was a green day, track every green day. Otherwise track every red day
                history_index = 0
                for index, _ in all_time_history.iterrows():
                    if history_index-1 >= 0:
                        # We cannot use open and closing same day data as it doesn't account for after hours price action
                        yesterdays_close = all_time_history['Close'].iloc[history_index-1]
                        todays_close = all_time_history['Close'].iloc[history_index]
                        yesterdays_open = all_time_history['Open'].iloc[history_index-1]
                        todays_open = all_time_history['Open'].iloc[history_index]
                        if yesterdays_close > 0 and todays_close > 0 and yesterdays_open > 0 and todays_open > 0:
                            # Green days
                            if green and todays_close > yesterdays_close:
                                percent_change = round(float(((todays_close - yesterdays_close) / yesterdays_close)*100), 2)
                                running_total[str(index.date())] = percent_change
                            # Red days
                            if not green and todays_close < yesterdays_close:
                                percent_change = round(float(((yesterdays_close - todays_close) / yesterdays_close)*100), 2)
                                percent_change = 0 - percent_change
                                running_total[str(index.date())] = percent_change
                    history_index += 1

                # Calculate mean and standard deviation
                mean = round(np.mean(list(running_total.values())), 2)
                std_dev = np.std(list(running_total.values()))

                # Calculate todays price change, add it to running total, and then check if todays date is in outliers before continuing
                today = intraday.index[-1].strftime('%Y-%m-%d')
                if green:
                    todays_change = round(float(((latest_intraday_close - previous_close) / previous_close)*100), 2)
                else:
                    todays_change = round(float(((previous_close - latest_intraday_close) / previous_close)*100), 2)
                    todays_change = 0 - todays_change
                
                running_total[str(today)] = todays_change
                
                # Calculate the threshold for numbers greater than 3 standard deviations
                if green:
                    threshold = mean + (3 * std_dev)
                    outliers = [num for num in list(running_total.values()) if num > threshold]
                else:
                    threshold = mean - (3 * std_dev)
                    outliers = [num for num in list(running_total.values()) if num < threshold]
                
                outlier_dates = []
                # Track every date that has an outlier movement
                for key, value in running_total.items():
                    if value in outliers:
                        outlier_dates.append(key)

                if str(today) in outlier_dates:
                                    # Day 1, 5, 20, counter
                    future_percent_changes = [0, 0, 0]

                    # Loop through dataframe and get all days where the move was > standard deviations from the mean
                    # and see what happened in the coming days
                    history_index = 0
                    big_move_counter = 0

                    day_one_changes = []
                    day_five_changes = []
                    day_twenty_changes = []
                
                    for index, _ in all_time_history.iterrows():
                        if str(index.date()) in outlier_dates:
                            historical_shared_helper_function(history_index, all_time_history, future_percent_changes, day_one_changes, day_five_changes, day_twenty_changes)

                        history_index += 1

                    big_move_counter = len(day_twenty_changes)

                    # Get our average future percentage changes
                    for index in range(len(future_percent_changes)): 
                        future_percent_changes[index] = round((future_percent_changes[index] / (big_move_counter)), 2)

                    plot = plotdata.draw_historical_box_plots(ticker, day_one_changes, day_five_changes, day_twenty_changes, todays_change, big_move_counter, future_percent_changes, "Big Mover", today)
                    mean_plots[ticker] = plot
                    historical_big_day_list.append(ticker)

                    try:
                        big_movers_market_cap_sorter[ticker] = float(yf.Ticker(ticker).info['marketCap'])
                    except:
                        print(f'No market cap information available for {ticker}')

        except KeyboardInterrupt:
            print('KeyboardInterrupt detected. Shutting down...')
            return mean_plots
        except Exception as e:
            print(f"{ticker} has thrown exception {e}")
            continue
    return mean_plots

"""
Get all of the daily close data for S&P 500, NASDAQ composite,
Dow Jones Industrial Average, and Russell 2000 on any given day in history.
S&P 500, NASDAQ composite, Dow Jones Industrial Average, Russell 2000
SPX, IXIC, DJI, RUT
"""
# Get today's date
today = datetime.now().strftime('%m-%d')
# today = '0x-0x'
def this_day_in_history(starting_day):
    # Our list of lists for each index's percentage changes
    percent_changes = []
    for index in indexes:
        try:
            this_index_percent_changes = []

            # Get all time data for our index
            data = yf.Ticker(index)
            hist = data.history(period="max")

            starting_year = 1985
            history_index = 0
            day_counter = 0
            for row, _ in hist.iterrows():
                if history_index-1 >= 0:
                    given_year = str(row.date().strftime('%Y'))
                    # Only track data that is at least as recent as our starting year
                    if int(given_year) >= starting_year:
                        day_date = str(row.date().strftime('%m-%d'))
                        if starting_day == day_date:
                            # Track total number of days
                            day_counter += 1
                            open = hist['Close'].iloc[history_index-1]
                            close = hist['Close'].iloc[history_index]
                            yesterday_open = hist['Open'].iloc[history_index-1]
                            intraday_open = hist['Open'].iloc[history_index]
                            if open > 0 and close > 0 and yesterday_open > 0 and intraday_open > 0:
                                # Get our percentage change and add it to this index's list
                                percent_change = future_averages_helper(open, close)
                                if not np.isnan(percent_change) and not np.isinf(percent_change):
                                    this_index_percent_changes.append(percent_change)
                history_index += 1
            percent_changes.append(this_index_percent_changes)
        
        except KeyboardInterrupt:
            print('KeyboardInterrupt detected. Shutting down...')
            return
        except Exception as e:
            print(f"{index} has thrown exception {e}")
            return
    plot = plotdata.draw_day_in_history_swarmplots(percent_changes, starting_day, day_counter, starting_year)
    this_day_in_history_plot[today] = plot
    return this_day_in_history_plot

"""
Find all historical instances where a stock had 5 days in a row up, or down. And then see what happened historically.
Only run this on stocks that are currently at 5 or more days up or down.
"""
# Only run this on close. Otherwise, a stock can start green and end red for the day, thus invalidating the data.
def five_days_straight():
    five_day_trend_plots = {}
    for ticker in tickers:
        try:
            if ticker not in historical_five_day_list:
                # Get a 5 day dataframe of a stocks price action
                data = yf.Ticker(ticker)
                hist = data.history(period="1mo")
                todays_close = hist['Close'].iloc[-1]

                today = hist.index[-1].strftime('%Y-%m-%d')

                # Make sure yfinance data is consistent
                previous_close = hist['Close'].iloc[-2]
                if not math.isclose(previous_close, data.info['previousClose'], rel_tol=0.001):
                    continue

                # exclude penny stocks, recent IPOs, and micro caps. 
                if hist['Close'].iloc[-1] < 1:
                    continue
                if int((data.history(period="max")).index[0].strftime('%Y')) > 2021:
                    continue
                info = data.info
                if float(info['marketCap']) < 150000000:
                    continue

                # See if today was green so we know what trend to look for
                green = todays_close > previous_close
                
                # See if we've had 5 red or green days in a row
                index = 0
                streak = 0
                for row, _ in hist.iterrows():
                    if index-1 >= 0:
                        if green:
                            if hist['Close'].iloc[index] > hist['Close'].iloc[index-1]:
                                streak += 1
                            else:
                                streak = 0
                        else:
                            if hist['Close'].iloc[index] < hist['Close'].iloc[index-1]:
                                streak += 1
                            else:
                                streak = 0
                    index += 1
                
                # If we haven't had 5 red or green days in a row, move onto the next stock
                if streak < 5:
                    continue

                all_time_history = data.history(period="max")

                count = 0
                history_index = 0
                future_percent_changes = [0, 0, 0]
                day_one_changes = []
                day_five_changes = []
                day_twenty_changes = []
                # If we have an instance of 5 or more {move} days in a row, start looking at the future data from the final day of that
                for row, _ in all_time_history.iterrows():
                    if history_index-1 >= 0:
                        open = all_time_history['Close'].iloc[history_index-1]
                        close = all_time_history['Close'].iloc[history_index]
                        yesterdays_open = all_time_history['Open'].iloc[history_index-1]
                        todays_open = all_time_history['Open'].iloc[history_index]
                        if history_index+4 < len(all_time_history):
                            # Yahoo finance has incorrect data sometimes. If any values are 0, we should ignore those rows
                            if close > 0 and open > 0 and yesterdays_open > 0 and todays_open > 0:
                                # Check if the day at history_index follows the trend
                                if green:
                                    check = close > open
                                else:
                                    check = close < open
                                # If the day at history_index follows the trend, add 1 to count
                                if check:
                                    count += 1
                                else:
                                    if count >= 5:
                                        historical_shared_helper_function(history_index, all_time_history, future_percent_changes, day_one_changes, day_five_changes, day_twenty_changes)
                                    count = 0
                            else:
                                count = 0
                    history_index += 1

                # The length of day_twenty_changes will always represent the total number of data points
                num_data_points = len(day_twenty_changes)

                # Get our average future percentage changes
                for index in range(len(future_percent_changes)): 
                    future_percent_changes[index] = round((future_percent_changes[index] / (num_data_points)), 2)

                todays_change = 0
                if green:
                    todays_change = round(float(((todays_close - previous_close) / previous_close)*100), 2)
                else:
                    todays_change = round(float(((previous_close - todays_close) / previous_close)*100), 2)
                    todays_change = 0 - todays_change

                plot = plotdata.draw_historical_box_plots(ticker, day_one_changes, day_five_changes, day_twenty_changes, todays_change, num_data_points, future_percent_changes, "Five Day Trend", today, streak)
                historical_five_day_list.append(ticker)
                five_day_trend_plots[ticker] = plot

                try:
                    runners_market_cap_sorter[ticker] = float(yf.Ticker(ticker).info['marketCap'])
                except:
                    print(f'No market cap information available for {ticker}')

        except KeyboardInterrupt:
            print('KeyboardInterrupt detected. Shutting down...')
            return five_day_trend_plots
        except Exception as e:
            print(f"{ticker} has thrown exception {e}")
            continue
    return five_day_trend_plots

############################################## HELPERS ##############################################

# This is a helper function to help calculate percentage change data based on an opening and closing price
def future_averages_helper(open, close):
    # Price was down at close
    if open > close:
        percent_change = round(float(((open - close) / open)*100), 2)
        percent_change = 0 - percent_change
    # Price was up at close
    else:
        percent_change = round(float(((close - open) / open)*100), 2)
    return percent_change

# This is a helper function to be shared by our historical averages functions. It takes your dataframe and gets the future data from 1, 5, and 20 trading days out
def historical_shared_helper_function(history_index, all_time_history, future_percent_changes, day_one_changes, day_five_changes, day_twenty_changes):
    starting_day_open = 0
    day_one_close = 0
    day_five_close = 0
    day_twenty_close = 0

    # Only do these calculations if we can look 20 days into the future
    if history_index+20 < len(all_time_history):
        day_one_close = all_time_history['Close'].iloc[history_index+1]
        day_five_close = all_time_history['Close'].iloc[history_index+5]
        day_twenty_close = all_time_history['Close'].iloc[history_index+20]

        # Get all our data for the different points we want in the future
        starting_day_open = all_time_history['Close'].iloc[history_index]
        if starting_day_open > 0 and day_one_close > 0 and day_five_close > 0 and day_twenty_close > 0:
            # Get the future percentage changes
            day_one_change = future_averages_helper(starting_day_open, day_one_close)
            day_five_change = future_averages_helper(starting_day_open, day_five_close)
            day_twenty_change = future_averages_helper(starting_day_open, day_twenty_close)

            future_percent_changes[0] += day_one_change
            future_percent_changes[1] += day_five_change
            future_percent_changes[2] += day_twenty_change

            # Use these for box and whisker plots
            day_one_changes.append(day_one_change)
            day_five_changes.append(day_five_change)
            day_twenty_changes.append(day_twenty_change)

##########################################################################################################################################

start_time = datetime_time(9, 0, 0)  # 9:00 AM cst
end_time = datetime_time(15, 0, 0)  # 3:00 PM cst
today_date = datetime.now().strftime('%Y-%m-%d')
env = os.getenv("ENV", "dev")
BOT_TOKEN = os.getenv("BOT_TOKEN")

if env == "dev":
    THIS_DAY_IN_HISTORY_CHANNEL_ID = int(os.getenv("THIS_DAY_IN_HISTORY_CHANNEL_ID_DEV"))
    ADX_GAPPER_ID = int(os.getenv("ADX_GAPPER_ID_DEV"))
    HOLY_GRAIL_ID = int(os.getenv("HOLY_GRAIL_ID_DEV"))
    TURTLE_SOUP_ID = int(os.getenv("TURTLE_SOUP_ID_DEV"))
    HISTORICAL_BIG_MOVERS_ID = int(os.getenv("HISTORICAL_BIG_MOVERS_ID_DEV"))
    HISTORICAL_FIVE_DAY_RUNNERS_ID = int(os.getenv("HISTORICAL_FIVE_DAY_RUNNERS_ID_DEV"))
    GENERAL_TOKEN = int(os.getenv("GENERAL_TOKEN_DEV"))
else:
    THIS_DAY_IN_HISTORY_CHANNEL_ID = int(os.getenv("THIS_DAY_IN_HISTORY_CHANNEL_ID_PROD"))
    ADX_GAPPER_ID = int(os.getenv("ADX_GAPPER_ID_PROD"))
    HOLY_GRAIL_ID = int(os.getenv("HOLY_GRAIL_ID_PROD"))
    TURTLE_SOUP_ID = int(os.getenv("TURTLE_SOUP_ID_PROD"))
    HISTORICAL_BIG_MOVERS_ID = int(os.getenv("HISTORICAL_BIG_MOVERS_ID_PROD"))
    HISTORICAL_FIVE_DAY_RUNNERS_ID = int(os.getenv("HISTORICAL_FIVE_DAY_RUNNERS_ID_PROD"))

print(f"Running in {env} mode")

class MyClient(discord.Client):
    async def setup_hook(self):
        print("Setup hook is running")
        self.bg_task = self.loop.create_task(self.run_scheduled_tasks())

    async def run_scheduled_tasks(self):
        print("Scheduled tasks function started")
        while True:
            now = datetime.now().time()
            print(f"Current time: {now}")

            if len(this_day_in_history_plot) == 0:
                await self.run_task(this_day_in_history, THIS_DAY_IN_HISTORY_CHANNEL_ID, today)

            if start_time <= now <= end_time:
                print("Running daily tasks")
                await self.run_task(turtle_soup, TURTLE_SOUP_ID)
                await self.run_task(holy_grail, HOLY_GRAIL_ID)
                await self.run_task(adx_gapper, ADX_GAPPER_ID)

                if today_date != today_check:
                    print("Market closed. Logging out.")
                    await self.close()
                    return
           
            if now >= end_time:
                print("Running end-of-day tasks")
                await self.run_task(mean_averages, HISTORICAL_BIG_MOVERS_ID)
                await self.run_task(five_days_straight, HISTORICAL_FIVE_DAY_RUNNERS_ID)

                if env == 'dev':
                    channel = self.get_channel(GENERAL_TOKEN)
                    await channel.send("[")
                    for signal in signal_tracker:
                        await channel.send(f"{str(signal)}, ")
                        await asyncio.sleep(1) 
                    await channel.send("]")

                    channel = self.get_channel(HISTORICAL_BIG_MOVERS_ID)
                    sorted_movers = dict(sorted(big_movers_market_cap_sorter.items(), key=lambda item: item[1], reverse=True))
                    await channel.send("Highest Market Cap:")
                    for stock in list(sorted_movers.keys()):
                        await channel.send(str(stock))
                        await asyncio.sleep(1)
                    await channel.send("^ Lowest Market Cap")

                    channel = self.get_channel(HISTORICAL_FIVE_DAY_RUNNERS_ID)
                    sorted_runners = dict(sorted(runners_market_cap_sorter.items(), key=lambda item: item[1], reverse=True))
                    await channel.send("Highest Market Cap:")
                    for stock in list(sorted_runners.keys()):
                        await channel.send(str(stock))
                        await asyncio.sleep(1)
                    await channel.send("^ Lowest Market Cap")
               
                if now >= end_time:
                    print("Logging out for the night.")
                    await self.close()
                    return
           
            await asyncio.sleep(60)  # Check every minute

    async def run_task(self, func, channel_id, *args):
        try:
            print(f"Running task: {func.__name__}")
            figures = await asyncio.to_thread(func, *args) if args else await asyncio.to_thread(func)
            if figures and isinstance(figures, dict):
                await self.send_chart(channel_id, figures)
            else:
                print(f"No valid figures returned by {func.__name__}")
        except Exception as e:
            print(f"Error in {func.__name__}: {e}")

    async def send_chart(self, channel_id, charts):
        channel = self.get_channel(channel_id)
        if channel:
            for key in charts:
                if isinstance(charts[key], io.BytesIO):
                    charts[key].seek(0)
                await channel.send(content=key, file=discord.File(charts[key], 'chart.png'))
                await asyncio.sleep(1)
                charts[key].close()
        else:
            print(f"Channel not found: {channel_id}")

    async def on_ready(self):
        print(f'We have logged in as {self.user}')

intents = discord.Intents.default()
intents.message_content = True
client = MyClient(intents=intents)

if __name__ == '__main__':
    client.run(BOT_TOKEN, reconnect=True)
