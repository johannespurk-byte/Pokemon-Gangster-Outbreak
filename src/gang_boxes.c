// Gangster Outbreak: the PC boxes are sorted by region. A Pokémon sent to the PC (caught with a full party, swapped
// out after a catch, a gift, a stolen trainer Pokémon) or deposited from the party goes to the box of its region;
// when those are full it goes to MIXED, then to any free box. Regional forms count for the region of their dex number.
#include "global.h"
#include "gang_boxes.h"
#include "pokedex.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "string_util.h"
#include "event_data.h"
#include "constants/flags.h"

#define BOX_MIXED (TOTAL_BOXES_COUNT - 1)
// set after the one-time sorting of an older save (free flags in FireRed/LeafGreen and in Emerald)
#if IS_FRLG
#define FLAG_GANG_BOXES_SORTED FLAG_0x150
#else
#define FLAG_GANG_BOXES_SORTED FLAG_UNUSED_0x020
#endif

static const u8 sText_Box[] = _("BOX"); // the default box names are "BOX1" .. "BOX14"

static const u8 *const sBoxNames[TOTAL_BOXES_COUNT] =
{
    COMPOUND_STRING("KANTO 1"), COMPOUND_STRING("KANTO 2"), COMPOUND_STRING("JOHTO"),
    COMPOUND_STRING("HOENN 1"), COMPOUND_STRING("HOENN 2"), COMPOUND_STRING("SINNOH"),
    COMPOUND_STRING("UNOVA 1"), COMPOUND_STRING("UNOVA 2"), COMPOUND_STRING("KALOS"),
    COMPOUND_STRING("ALOLA"), COMPOUND_STRING("GALAR"), COMPOUND_STRING("PALDEA 1"),
    COMPOUND_STRING("PALDEA 2"), COMPOUND_STRING("MIXED"),
};

struct RegionBoxes
{
    u16 lastDexNum;
    u8 firstBox;
    u8 numBoxes;
};

static const struct RegionBoxes sRegions[] =
{
    {151, 0, 2},    // Kanto
    {251, 2, 1},    // Johto
    {386, 3, 2},    // Hoenn
    {493, 5, 1},    // Sinnoh
    {649, 6, 2},    // Unova
    {721, 8, 1},    // Kalos
    {809, 9, 1},    // Alola (with Meltan / Melmetal)
    {905, 10, 1},   // Galar (with Hisui)
    {1025, 11, 2},  // Paldea
};

static s32 FreeSpotIn(u32 box)
{
    u32 pos;

    for (pos = 0; pos < IN_BOX_COUNT; pos++)
    {
        if (GetBoxMonData(GetBoxedMonPtr(box, pos), MON_DATA_SPECIES) == SPECIES_NONE)
            return pos;
    }
    return -1;
}

static bool32 TryBox(u32 box, u8 *boxOut, u8 *posOut)
{
    s32 pos = FreeSpotIn(box);

    if (pos < 0)
        return FALSE;
    *boxOut = box;
    *posOut = pos;
    return TRUE;
}

static const struct RegionBoxes *RegionOf(u16 species)
{
    u32 dexNum = SpeciesToNationalPokedexNum(species);
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sRegions); i++)
    {
        if (dexNum != 0 && dexNum <= sRegions[i].lastDexNum)
            return &sRegions[i];
    }
    return NULL;
}

static bool32 TryRegionBoxes(const struct RegionBoxes *region, u8 *boxOut, u8 *posOut)
{
    u32 box;

    if (region == NULL)
        return FALSE;
    for (box = region->firstBox; box < region->firstBox + region->numBoxes; box++)
    {
        if (TryBox(box, boxOut, posOut))
            return TRUE;
    }
    return FALSE;
}

bool32 GangBoxes_FindSlot(u16 species, u8 *boxOut, u8 *posOut)
{
    u32 box;

    if (TryRegionBoxes(RegionOf(species), boxOut, posOut))
        return TRUE;
    if (TryBox(BOX_MIXED, boxOut, posOut))
        return TRUE;
    for (box = 0; box < TOTAL_BOXES_COUNT; box++)
    {
        if (TryBox(box, boxOut, posOut))
            return TRUE;
    }
    return FALSE;
}

// box names: new games get the region names; older saves get them for every box still called "BOX<n>"
void GangBoxes_SetNames(bool32 onlyDefaultNames)
{
    u8 defaultName[BOX_NAME_LENGTH + 1];
    u32 box;

    for (box = 0; box < TOTAL_BOXES_COUNT; box++)
    {
        u8 *name = GetBoxNamePtr(box);

        if (onlyDefaultNames)
        {
            u8 *end = StringCopy(defaultName, sText_Box);
            ConvertIntToDecimalStringN(end, box + 1, STR_CONV_MODE_LEFT_ALIGN, 2);
            if (StringCompare(name, defaultName) != 0)
                continue;
        }
        StringCopy(name, sBoxNames[box]);
    }
}

// once per save file (on the first visit to the PC): move every Pokémon that is not in a box of its region there,
// as far as those boxes have room; the rest stays where it is (or goes to MIXED if it has room). Works in place.
void GangBoxes_SortOnce(void)
{
    u32 box, pos, pass;
    bool32 moved;

    if (FlagGet(FLAG_GANG_BOXES_SORTED))
        return;
    FlagSet(FLAG_GANG_BOXES_SORTED);
    for (pass = 0; pass < 4; pass++) // moving a Pokémon out of a box can free room for another one
    {
        moved = FALSE;
        for (box = 0; box < TOTAL_BOXES_COUNT; box++)
        {
            for (pos = 0; pos < IN_BOX_COUNT; pos++)
            {
                struct BoxPokemon *mon = GetBoxedMonPtr(box, pos);
                u16 species = GetBoxMonData(mon, MON_DATA_SPECIES);
                const struct RegionBoxes *region;
                u8 newBox, newPos;

                if (species == SPECIES_NONE)
                    continue;
                region = RegionOf(species);
                if (region != NULL && box >= region->firstBox && box < region->firstBox + region->numBoxes)
                    continue; // already home
                if (!TryRegionBoxes(region, &newBox, &newPos))
                {
                    if (box == BOX_MIXED || !TryBox(BOX_MIXED, &newBox, &newPos))
                        continue;
                }
                CopyMon(GetBoxedMonPtr(newBox, newPos), mon, sizeof(*mon));
                ZeroBoxMonAt(box, pos);
                moved = TRUE;
            }
        }
        if (!moved)
            break;
    }
}
