import asyncio
import os
from typing import List, Optional

import aiohttp
from dotenv import load_dotenv


class Media:
    def __init__(self, url: str, description: str = "ok", spoiler: bool = False) -> None:
        self.base_json = {"media": {"url": url, "description": description, "spoiler": spoiler}} 

class Section:
    def __init__(self, id: int = 0) -> None:
        self.components = []

        self.base_json = {"type": 9, "id": id, "components": self.components}

    def add_text_display(self, content: str, id: int = 0):
        self.components.append({"type": 10, "id": id, "content": content})

    def add_button(
        self,
        label: str,
        style: int = 1,
        id: int = 0,
        custom_id: Optional[str] = "fart",
        url: Optional[str] = None,
        disabled: bool = False,
    ):
        if (style == 5) and url is None:
            raise ValueError("If Style is 5, link needs to be specified")
        self.base_json["accessory"] = {
            "type": 2,
            "style": style,
            "label": label,
            "id": id,
            "custom_id": custom_id,
            "url": url,
            "disabled": disabled,
        }

    def add_thumbnail(
        self, media: Media 
    ):
        self.base_json["accessory"] = media.base_json
        self.base_json["accessory"].update({"type": 11})

class MediaGallery:
    def __init__(self, id: int = 0) -> None:
        self.items = []
        self.base_json = {"type": 12, "items": self.items, "id": id}

    def add_media(self, media: Media):
        self.items.append(media.base_json)

class Separator:
    def __init__(self, divider: bool = True, spacing: int = 1) -> None:
        self.base_json = {"type": 14, "divider": divider, "spacing": spacing}
        

class Container:
    def __init__(self, accent_color: Optional[int] = None, spoiler: bool = False) -> None:
        self.components = []
        self.base_json = {"type": 17, "components": self.components, "spoiler": spoiler, }

        if accent_color is not None:
            self.base_json.update({"accent_color": accent_color})

    def add_text_display(self, content: str, id: int = 0):
        self.components.append({"type": 10, "id": id, "content": content})

    def add_section(self, section: Section):
        self.components.append(section.base_json)

    def add_media_gallery(self, media_gallery: MediaGallery):
        self.components.append(media_gallery.base_json)
        
    def add_separator(self, divider: bool = True, spacing: int = 1):
        self.components.append({"type": 14, "divider": divider, "spacing": spacing})

class ComponentsV2:
    def __init__(self, token: str, flags: int = 1 << 15) -> None:
        self.token = token
        self.components = []
        self.base_json = {"flags": flags, "components": self.components}

    def add_text_display(self, content: str, id: int = 0):
        self.components.append({"type": 10, "id": id, "content": content})
    
    def add_separator(self, divider: bool = True, spacing: int = 1):
        self.components.append({"type": 14, "divider": divider, "spacing": spacing})

    def add_section(self, section: Section):
        self.components.append(section.base_json)

    def add_media_gallery(self, media_gallery: MediaGallery):
        self.components.append(media_gallery.base_json)

    def add_container(self, container: Container):
        self.components.append(container.base_json)

    async def send(self, channel_id: int):
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"https://discord.com/api/v9/channels/{channel_id}/messages",
                headers={"authorization": f"Bot {self.token}"},
                json=self.base_json,
            ) as resp:
                if resp.ok:
                    return
                else:
                    async with session.post(
                        f"https://discord.com/api/v9/channels/{channel_id}/messages",
                        headers={"authorization": f"Bot {self.token}"},
                        json={"content": f"{(await resp.text())}"},
                    ) as resp:
                        if resp.ok:
                            return


if __name__ == "__main__":
    load_dotenv()

    async def main():
        comp = ComponentsV2(os.environ["TOKEN"])

        container = Container()
        container.add_text_display("# Chrono2 Explained")
        container.add_separator()
        container.add_text_display("## Damage Recording")
        container.add_text_display("Damage Recording starts after the first instance of Temporal rift is applied. Any instance of recorded damage is converted to True Damage, which is damage without the effects of secondary modifiers, other than crit mod and weapon boosts. This True Damage conversion does not apply to DoT damage. It records damage over a period of 10 seconds. If it exceeds 10s, the earliest instance of damage is omitted, and adds the newest instance to the front of the queue. Take a look at [this example](https://streamable.com/msrl8) for an illustration on how it works. The recorded damage when you nuke is summed together at the end when you nuke.")
        container.add_separator()
        container.add_text_display("## Rift Modifiers")
        container.add_text_display("Temporal Rift stacks multiply the damage dealt from your nuke. The multipliers are as follows:\n- 1 Stack = 0.5x\n- 2 Stacks = 0.7x\n- 3 Stacks = 1x\n- 4 Stacks or more = 1.5x\n\nThese are used in conjunction with the total damage recorded from the previous step to help calculate your nuke.")
        container.add_separator()
        container.add_text_display("## Nuke Coefficients")
        container.add_text_display("""Each chrono has a coefficient tied to their nukes that is another multiplier used in calculating your nuke. Each chrono has a different coefficient, here's a list:
CDK: 1.45
CMD: 1.3
CCR: 1
CMP: 1
TCM: 1.3
ICM: 1.5
SSOT: 0.2
TK: 1
Nechronomancer: 0.3
CSS: 0.3

This is why certain chronos deal more damage on their nukes than other chronos, CDK and ICM/ECM have the largest coefficients.
""")
        container.add_separator()
        container.add_text_display("## Modifiers & DoT Nukes")
        container.add_text_display("For regular nukes, the damage calculation just does this:\nPhysical: `recorded_damage * coefficient * rift_mod * crit_mod * weapon_boosts * all_out * phy_out`\nMagical: `recorded_damage * coefficient * rift_mod * crit_mod * weapon_boosts * all_out * mag_out`\nIf you haven't noticed, during recorded damage conversion, it also uses weapon boosts and crit mod, which basically means you've effectively got exponential scaling on nukes when you're dealing with weapon boost and crits. This is why weapon boosts are so important.\n\nFor DoT nukes, the damage calculation is slightly different. This is because the damage pipeline separates into static/dynamic modifiers. Static Modifiers are what are used for calculating DoT nukes, in the case of DoTs it's only applicable for DoT Out and All Out. DoT Out is effectively impossible to obtain normally, so the only relevant stat here is All Out. The damage calculation for DoT nukes is as follows:\n`recorded_damage * coefficient * rift_mod * all_out_mod`\nThis is why SSOT is only able to achieve infinite scaling in parties, because it gets enough All Out through supports.")
        container.add_separator()
        comp.add_container(container)
        await comp.send(1356367478489354430)

    asyncio.run(main())
