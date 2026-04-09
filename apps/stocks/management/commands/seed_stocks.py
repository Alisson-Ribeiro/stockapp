"""
Management command: popula o banco com ações B3, stocks americanos e criptomoedas.
Uso: python manage.py seed_stocks
"""
from django.core.management.base import BaseCommand
from apps.stocks.models import Stock

B3_STOCKS = [
    ('PETR4.SA',  'Petróleo Brasileiro S.A. - Petrobras',              'Energia'),
    ('VALE3.SA',  'Vale S.A.',                                          'Mineração'),
    ('ITUB4.SA',  'Itaú Unibanco Holding S.A.',                        'Financeiro'),
    ('BBDC4.SA',  'Banco Bradesco S.A.',                                'Financeiro'),
    ('ABEV3.SA',  'Ambev S.A.',                                         'Consumo'),
    ('WEGE3.SA',  'WEG S.A.',                                           'Industriais'),
    ('MGLU3.SA',  'Magazine Luiza S.A.',                                'Varejo'),
    ('RENT3.SA',  'Localiza Rent a Car S.A.',                           'Transportes'),
    ('BBAS3.SA',  'Banco do Brasil S.A.',                               'Financeiro'),
    ('SUZB3.SA',  'Suzano S.A.',                                        'Papel e Celulose'),
    ('RADL3.SA',  'RaiaDrogasil S.A.',                                  'Saúde'),
    ('LREN3.SA',  'Lojas Renner S.A.',                                  'Varejo'),
    ('JBSS3.SA',  'JBS S.A.',                                           'Alimentos'),
    ('GGBR4.SA',  'Gerdau S.A.',                                        'Siderurgia'),
    ('BPAC11.SA', 'Banco BTG Pactual S.A.',                             'Financeiro'),
    ('HAPV3.SA',  'Hapvida Participações e Investimentos S.A.',         'Saúde'),
    ('CSAN3.SA',  'Cosan S.A.',                                         'Energia'),
    ('RAIL3.SA',  'Rumo S.A.',                                          'Transportes'),
    ('VBBR3.SA',  'Vibra Energia S.A.',                                 'Energia'),
    ('PRIO3.SA',  'PRIO S.A.',                                          'Energia'),
    ('SBSP3.SA',  'Sabesp',                                             'Saneamento'),
    ('ELET3.SA',  'Eletrobras',                                         'Energia Elétrica'),
    ('CMIG4.SA',  'Cemig',                                              'Energia Elétrica'),
    ('KLBN11.SA', 'Klabin S.A.',                                        'Papel e Celulose'),
    ('ENEV3.SA',  'Eneva S.A.',                                         'Energia Elétrica'),
    ('CPLE6.SA',  'Copel',                                              'Energia Elétrica'),
    ('EMBR3.SA',  'Embraer S.A.',                                       'Aeroespacial'),
    ('COGN3.SA',  'Cogna Educação',                                     'Educação'),
    ('LWSA3.SA',  'Locaweb Serviços de Internet S.A.',                  'Tecnologia'),
    ('TOTS3.SA',  'TOTVS S.A.',                                         'Tecnologia'),
]

USA_STOCKS = [
    ('AAPL',  'Apple Inc.',                           'Tecnologia'),
    ('MSFT',  'Microsoft Corporation',                'Tecnologia'),
    ('GOOGL', 'Alphabet Inc.',                        'Tecnologia'),
    ('AMZN',  'Amazon.com Inc.',                      'E-commerce'),
    ('META',  'Meta Platforms Inc.',                  'Tecnologia'),
    ('TSLA',  'Tesla Inc.',                           'Automóveis'),
    ('NVDA',  'NVIDIA Corporation',                   'Semicondutores'),
    ('BRK-B', 'Berkshire Hathaway Inc.',              'Financeiro'),
    ('JPM',   'JPMorgan Chase & Co.',                 'Financeiro'),
    ('V',     'Visa Inc.',                            'Financeiro'),
    ('JNJ',   'Johnson & Johnson',                    'Saúde'),
    ('WMT',   'Walmart Inc.',                         'Varejo'),
    ('XOM',   'Exxon Mobil Corporation',              'Energia'),
    ('UNH',   'UnitedHealth Group Incorporated',      'Saúde'),
    ('MA',    'Mastercard Incorporated',              'Financeiro'),
    ('PG',    'Procter & Gamble Co.',                 'Consumo'),
    ('HD',    'The Home Depot Inc.',                  'Varejo'),
    ('BAC',   'Bank of America Corporation',          'Financeiro'),
    ('NFLX',  'Netflix Inc.',                         'Entretenimento'),
    ('AMD',   'Advanced Micro Devices Inc.',          'Semicondutores'),
]

CRYPTO_STOCKS = [
    ('BTC-USD',  'Bitcoin',          'Cripto'),
    ('ETH-USD',  'Ethereum',         'Cripto'),
    ('BNB-USD',  'BNB',              'Cripto'),
    ('SOL-USD',  'Solana',           'Cripto'),
    ('XRP-USD',  'XRP',              'Cripto'),
    ('ADA-USD',  'Cardano',          'Cripto'),
    ('DOGE-USD', 'Dogecoin',         'Cripto'),
    ('AVAX-USD', 'Avalanche',        'Cripto'),
    ('DOT-USD',  'Polkadot',         'Cripto'),
    ('MATIC-USD','Polygon',          'Cripto'),
    ('LINK-USD', 'Chainlink',        'Cripto'),
    ('UNI-USD',  'Uniswap',          'Cripto'),
    ('LTC-USD',  'Litecoin',         'Cripto'),
    ('ATOM-USD', 'Cosmos',           'Cripto'),
    ('NEAR-USD', 'NEAR Protocol',    'Cripto'),
]


class Command(BaseCommand):
    help = 'Popula o banco de dados com ações B3, stocks americanos e criptomoedas'

    def handle(self, *args, **options):
        datasets = [
            (B3_STOCKS,     Stock.MARKET_BR,     'Ações B3'),
            (USA_STOCKS,    Stock.MARKET_USA,    'Stocks USA'),
            (CRYPTO_STOCKS, Stock.MARKET_CRYPTO, 'Criptomoedas'),
        ]

        total_created = 0

        for stocks, market, label in datasets:
            created_count = 0
            self.stdout.write(f'\n--- {label} ---')

            for symbol, name, sector in stocks:
                obj, created = Stock.objects.get_or_create(
                    symbol=symbol,
                    defaults={'name': name, 'sector': sector, 'market': market},
                )
                if not created and obj.market != market:
                    obj.market = market
                    obj.save(update_fields=['market'])
                    self.stdout.write(f'  ~ {symbol} (market atualizado)')
                elif created:
                    created_count += 1
                    self.stdout.write(f'  + {symbol}')

            self.stdout.write(
                self.style.SUCCESS(
                    f'  {created_count} criados. '
                    f'{len(stocks) - created_count} já existiam.'
                )
            )
            total_created += created_count

        self.stdout.write(
            self.style.SUCCESS(f'\nTotal: {total_created} ativos criados.')
        )
