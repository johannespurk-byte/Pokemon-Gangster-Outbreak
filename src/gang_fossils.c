// Gangster Outbreak: random fossils in the YELL MINE (Mt. Moon B2F) and a lab on GALAXY ISLE that revives all of them.
// The two fossils in the mine are fixed per save file (GangRandom_Hash), so reloading does not reroll them.
#include "global.h"
#include "event_data.h"
#include "item.h"
#include "gang_random.h"
#include "constants/items.h"
#include "constants/species.h"

struct GangFossil
{
    u16 item;
    u16 species;
};

// index 1..3 keep the values of the original lab script (HELIX_FOSSIL, DOME_FOSSIL, OLD_AMBER)
static const struct GangFossil sFossils[] =
{
    [1]  = {ITEM_HELIX_FOSSIL, SPECIES_OMANYTE},
    [2]  = {ITEM_DOME_FOSSIL,  SPECIES_KABUTO},
    [3]  = {ITEM_OLD_AMBER,    SPECIES_AERODACTYL},
    [4]  = {ITEM_ROOT_FOSSIL,  SPECIES_LILEEP},
    [5]  = {ITEM_CLAW_FOSSIL,  SPECIES_ANORITH},
    [6]  = {ITEM_SKULL_FOSSIL, SPECIES_CRANIDOS},
    [7]  = {ITEM_ARMOR_FOSSIL, SPECIES_SHIELDON},
    [8]  = {ITEM_COVER_FOSSIL, SPECIES_TIRTOUGA},
    [9]  = {ITEM_PLUME_FOSSIL, SPECIES_ARCHEN},
    [10] = {ITEM_JAW_FOSSIL,   SPECIES_TYRUNT},
    [11] = {ITEM_SAIL_FOSSIL,  SPECIES_AMAURA},
};
#define NUM_FOSSILS (ARRAY_COUNT(sFossils) - 1)

// VAR_0x8004 / VAR_0x8005 = item of the left / right fossil in the YELL MINE (always two different ones)
void GangFossils_MtMoonPair(void)
{
    u32 a = 1 + GangRandom_Hash(0xF0551, 1, 0, 0) % NUM_FOSSILS;
    u32 b = 1 + GangRandom_Hash(0xF0551, 2, 0, 0) % (NUM_FOSSILS - 1);

    if (b >= a)
        b++;
    gSpecialVar_0x8004 = sFossils[a].item;
    gSpecialVar_0x8005 = sFossils[b].item;
}

// in: VAR_0x8004 = fossil index (1..11); out: VAR_0x8005 = species, VAR_0x8006 = item (both 0 for a bad index)
void GangFossils_Info(void)
{
    u32 i = gSpecialVar_0x8004;

    gSpecialVar_0x8005 = (i >= 1 && i <= NUM_FOSSILS) ? sFossils[i].species : 0;
    gSpecialVar_0x8006 = (i >= 1 && i <= NUM_FOSSILS) ? sFossils[i].item : 0;
}

// VAR_RESULT = how many different fossils are in the bag
void GangFossils_CountInBag(void)
{
    u32 i, n = 0;

    for (i = 1; i <= NUM_FOSSILS; i++)
    {
        if (CheckBagHasItem(sFossils[i].item, 1))
            n++;
    }
    gSpecialVar_Result = n;
}
