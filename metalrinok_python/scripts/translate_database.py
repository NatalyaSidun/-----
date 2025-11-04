"""
Script to translate database content from Russian to Ukrainian
Translates product names, market names, and indicator names
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.database import get_database_manager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Translation dictionary: Russian -> Ukrainian
TRANSLATIONS = {
    # Products (продукты)
    'prod': {
        'Рулоны': 'Рулони',
        'Лист толстый': 'Лист товстий',
        'Лист тонкий': 'Лист тонкий',
        'Лист товстый': 'Лист товстий',  # Alternative spelling
    },
    
    # Markets (рынки)
    'market': {
        'Украина': 'Україна',
        'СНГ': 'СНД',
        'Дальнее зарубежье': 'Далеке зарубіжжя',
    },
    
    # Indicators (показатели)
    'pokaz': {
        'Оптовая цена': 'Оптова ціна',
        'Оптовая цена, грн/т': 'Оптова ціна, грн/т',
        'Удельная себестоимость': 'Питома собівартість',
        'Удельная себестоимость, грн/т': 'Питома собівартість, грн/т',
        'Удельные переменные затраты': 'Питомі змінні витрати',
        'Удельные переменные затраты, грн/т': 'Питомі змінні витрати, грн/т',
        'Рентабельность продукции': 'Рентабельність продукції',
        'Рентабельность продукции, %': 'Рентабельність продукції, %',
        'Рентабельность продаж': 'Рентабельність продажів',
        'Рентабельность продаж, %': 'Рентабельність продажів, %',
        'Постоянные затраты (весь объём), тыс. грн': 'Постійні витрати (весь об\'єм), тис. грн',
        'Постоянные затраты на весь объём': 'Постійні витрати на весь об\'єм',
        'Объём': 'Об\'єм',
        'Объём, т': 'Об\'єм, т',
        'Объём продукции': 'Об\'єм продукції',
        'Доля продукции на сегмент': 'Частка продукції на сегмент',
        'Доля продукции в объёме поставок на сегмент': 'Частка продукції в об\'ємі поставок на сегмент',
        'Удельные постоянные': 'Питомі постійні',
    },
    
    # Units (единицы измерения)
    'units': {
        'грн/т': 'грн/т',  # Already in Ukrainian abbreviation
        'тыс. грн': 'тис. грн',
        'т': 'т',
        'тонн': 'тонн',  # Already in Ukrainian
        '%': '%',
    }
}


def translate_table(table_name: str, name_column: str, id_column: str, translations: dict):
    """
    Translate values in a database table
    
    Args:
        table_name: Name of the table
        name_column: Column with names to translate
        id_column: ID column for updates
        translations: Dictionary of Russian -> Ukrainian translations
    """
    from core.database import fix_text_encoding
    
    db = get_database_manager()
    
    try:
        # Get all records (use fix_text_encoding to handle double encoding)
        query_sql = f"SELECT {id_column}, {fix_text_encoding(f'{table_name}.{name_column}')} as {name_column} FROM {table_name}"
        records = db.execute_query(query_sql)
        
        updated_count = 0
        
        for record in records:
            current_name = record[name_column]
            record_id = record[id_column]
            
            # Check if translation exists (try both encoded and decoded versions)
            ukrainian_name = None
            if current_name in translations:
                ukrainian_name = translations[current_name]
            else:
                # Try to find by normalized comparison (case-insensitive, trimmed)
                normalized_current = current_name.strip()
                for ru_name, uk_name in translations.items():
                    if ru_name.strip() == normalized_current:
                        ukrainian_name = uk_name
                        break
            
            if ukrainian_name and current_name != ukrainian_name:
                # Update record using execute_non_query
                update_query = f"""
                    UPDATE {table_name} 
                    SET {name_column} = :ukrainian_name 
                    WHERE {id_column} = :record_id
                """
                
                db.execute_non_query(update_query, {
                    'ukrainian_name': ukrainian_name,
                    'record_id': record_id
                })
                
                updated_count += 1
                logger.info(f"  {table_name}[{record_id}]: '{current_name}' -> '{ukrainian_name}'")
        
        logger.info(f"✓ Updated {updated_count} records in {table_name}")
        return updated_count
        
    except Exception as e:
        logger.error(f"Error translating {table_name}: {e}", exc_info=True)
        return 0


def translate_database():
    """Translate all database content to Ukrainian"""
    logger.info("Starting database translation to Ukrainian...")
    
    total_updated = 0
    
    # Translate products
    logger.info("\nTranslating products...")
    count = translate_table('prod', 'nam_prod', 'id_prod', TRANSLATIONS['prod'])
    total_updated += count
    
    # Translate markets
    logger.info("\nTranslating markets...")
    count = translate_table('market', 'nam_market', 'id_market', TRANSLATIONS['market'])
    total_updated += count
    
    # Translate indicators
    logger.info("\nTranslating indicators...")
    count = translate_table('pokaz', 'nam_pokaz', 'id_pokaz', TRANSLATIONS['pokaz'])
    total_updated += count
    
    # Translate units in pokaz table (ed_izm_p column)
    logger.info("\nTranslating units in pokaz...")
    from core.database import fix_text_encoding
    
    db = get_database_manager()
    try:
        query_sql = f"SELECT id_pokaz, {fix_text_encoding('pokaz.ed_izm_p')} as ed_izm_p FROM pokaz WHERE ed_izm_p IS NOT NULL"
        records = db.execute_query(query_sql)
        
        unit_updated = 0
        for record in records:
            current_unit = record['ed_izm_p']
            record_id = record['id_pokaz']
            
            if current_unit in TRANSLATIONS['units']:
                ukrainian_unit = TRANSLATIONS['units'][current_unit]
                
                if current_unit != ukrainian_unit:
                    update_query = """
                        UPDATE pokaz 
                        SET ed_izm_p = :ukrainian_unit 
                        WHERE id_pokaz = :record_id
                    """
                    
                    db.execute_non_query(update_query, {
                        'ukrainian_unit': ukrainian_unit,
                        'record_id': record_id
                    })
                    
                    unit_updated += 1
                    logger.info(f"  pokaz[{record_id}]: '{current_unit}' -> '{ukrainian_unit}'")
        
        logger.info(f"✓ Updated {unit_updated} units in pokaz")
        total_updated += unit_updated
        
    except Exception as e:
        logger.error(f"Error translating units: {e}", exc_info=True)
    
    logger.info(f"\n{'='*50}")
    logger.info(f"Translation complete! Total records updated: {total_updated}")
    logger.info(f"{'='*50}")
    
    return total_updated


if __name__ == "__main__":
    print("=" * 50)
    print("Database Translation Script")
    print("Translating from Russian to Ukrainian")
    print("=" * 50)
    
    try:
        count = translate_database()
        print(f"\n✅ Successfully translated {count} records!")
        print("\nNote: Some values might already be in Ukrainian.")
    except Exception as e:
        print(f"\n❌ Error during translation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
