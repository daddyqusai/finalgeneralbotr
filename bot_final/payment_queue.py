"""
Queue System - معالجة المدفوعات بشكل منظم
✅ يعالج 1000+ طلب بشكل منظم
✅ لا يحمّل الـ API دفعة واحدة
✅ Batch Processing (50 في المرة)
"""

import asyncio
import logging
from typing import Dict, Callable
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class PaymentJob:
    """مهمة دفع"""
    user_id: int
    txid: str
    network: str
    amount: float = 100.0
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


class PaymentQueue:
    """
    Queue للمدفوعات
    - يعالج 50 طلب في كل دفعة
    - تأخير 0.5 ثانية بين الدفعات
    - لا rate limiting من APIs
    """
    
    def __init__(self, batch_size=50, delay_between_batches=0.5):
        self.queue = asyncio.Queue(maxsize=10000)
        self.batch_size = batch_size
        self.delay = delay_between_batches
        self.processing = False
        self.stats = {
            'total_processed': 0,
            'successful': 0,
            'failed': 0
        }
    
    async def add_job(self, job: PaymentJob):
        """إضافة مهمة للـ queue"""
        await self.queue.put(job)
        logger.info(f"📥 أضيف للـ queue: {job.user_id} (حجم: {self.queue.qsize()})")
    
    async def process_batch(self, jobs: list, processor: Callable):
        """معالجة دفعة من المهام"""
        tasks = []
        for job in jobs:
            tasks.append(processor(job))
        
        # تنفيذ متزامن
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # تحديث الإحصائيات
        for result in results:
            if isinstance(result, Exception):
                self.stats['failed'] += 1
                logger.error(f"❌ فشل: {result}")
            else:
                self.stats['successful'] += 1
        
        self.stats['total_processed'] += len(jobs)
    
    async def start_worker(self, processor: Callable):
        """بدء معالج الـ queue"""
        self.processing = True
        logger.info("🚀 بدء معالج الـ Queue")
        
        while self.processing:
            batch = []
            
            # جمع دفعة
            while len(batch) < self.batch_size:
                try:
                    job = await asyncio.wait_for(
                        self.queue.get(),
                        timeout=1.0
                    )
                    batch.append(job)
                except asyncio.TimeoutError:
                    break
            
            # معالجة الدفعة
            if batch:
                logger.info(f"⚙️ معالجة دفعة: {len(batch)} مهمة")
                await self.process_batch(batch, processor)
                
                # تأخير بين الدفعات
                await asyncio.sleep(self.delay)
            else:
                # لا مهام - انتظار قصير
                await asyncio.sleep(0.1)
    
    def stop(self):
        """إيقاف المعالج"""
        self.processing = False
        logger.info("⏹️ إيقاف معالج الـ Queue")
    
    def get_stats(self) -> Dict:
        """إحصائيات الـ queue"""
        return {
            **self.stats,
            'queue_size': self.queue.qsize(),
            'success_rate': (
                self.stats['successful'] / self.stats['total_processed'] * 100
                if self.stats['total_processed'] > 0 else 0
            )
        }


# مثال الاستخدام
async def verify_payment(job: PaymentJob):
    """معالج الدفع"""
    logger.info(f"✅ معالجة: {job.user_id} - {job.txid}")
    
    # التحقق من المعاملة
    # await usdt_verifier.verify(...)
    
    # تفعيل المستخدم
    # db.verify_user(job.user_id, job.txid, job.amount)
    
    await asyncio.sleep(0.1)  # محاكاة
    return True


async def main():
    """مثال تشغيل"""
    queue = PaymentQueue(batch_size=50, delay_between_batches=0.5)
    
    # بدء المعالج
    worker = asyncio.create_task(queue.start_worker(verify_payment))
    
    # محاكاة 1000 طلب
    for i in range(1000):
        job = PaymentJob(
            user_id=i,
            txid=f"TX{i:06d}",
            network="BEP20"
        )
        await queue.add_job(job)
    
    # انتظار المعالجة
    while queue.queue.qsize() > 0:
        await asyncio.sleep(1)
        stats = queue.get_stats()
        print(f"📊 معالج: {stats['total_processed']}/1000")
    
    queue.stop()
    await worker
    
    # النتائج
    final_stats = queue.get_stats()
    print(f"\n✅ انتهى!")
    print(f"   معالج: {final_stats['total_processed']}")
    print(f"   نجح: {final_stats['successful']}")
    print(f"   فشل: {final_stats['failed']}")
    print(f"   نسبة النجاح: {final_stats['success_rate']:.1f}%")


if __name__ == "__main__":
    asyncio.run(main())
